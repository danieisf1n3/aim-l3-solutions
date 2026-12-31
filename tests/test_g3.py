"""G3 Tool Calling & MCP. Không gọi model, không cần mạng."""
import asyncio
import json
import tempfile

import pytest

from common.llm import ROOT
from tools_mcp import api_request, client_check, host, issues, tool_choice_eval

COMMENT = {"issue_key": "SHOP-101", "body": "Đã tái hiện", "idempotency_key": "shop-101-note-1"}


@pytest.fixture(autouse=True)
def clean_comments():
    issues.COMMENTS.clear()


def call(name, approve=False, **args):
    return host.execute({"id": "t1", "name": name, "input": args}, approve=lambda _: approve)


def test_ask_policy_and_idempotent_write():
    assert call("add_comment", **COMMENT)["is_error"] and not issues.COMMENTS
    first, again = call("add_comment", True, **COMMENT), call("add_comment", True, **COMMENT)
    assert not first["is_error"] and first == again and len(issues.COMMENTS) == 1
    assert call("add_comment", True, **{**COMMENT, "body": "khác"})["is_error"]


def test_denied_tool_is_not_offered():
    assert "delete_issue" not in host.offered()
    assert "delete_issue" not in call("nope")["content"]
    assert call("delete_issue", True, issue_key="SHOP-101")["is_error"]


def test_server_denies_writes_and_never_leaks_token():
    token = "tok-GIA-7f3a91-khong-duoc-lo"
    with tempfile.TemporaryFile("w+", encoding="utf-8") as errlog:
        out = asyncio.run(client_check.check({"AIM_ISSUES_TOKEN": token}, errlog))
        errlog.seek(0)
        stderr = errlog.read()
    denied = [k for k in out if k.startswith(("delete_issue", "add_comment"))]
    assert len(denied) == 2 and all(out[k][0] for k in denied)
    assert stderr.count('"allowed": false') == 2  # chắc chắn đã đọc được stderr của server
    assert token not in stderr and token not in json.dumps(out, ensure_ascii=False)


def test_strict_request_uses_auto_or_none():
    body = api_request.build_request("SHOP-101 thế nào?", "model-x")
    assert body["tool_choice"] == {"type": "auto"}
    assert api_request.build_request("Chào", "model-x", use_tools=False)["tool_choice"] == {"type": "none"}
    assert {t["name"] for t in body["tools"]} == set(host.offered())
    for tool in body["tools"]:
        assert tool["strict"] is True and tool["input_schema"]["additionalProperties"] is False
        assert not any(f'"{word}"' in json.dumps(tool["input_schema"]) for word in api_request.UNSUPPORTED)


def test_parallel_results_share_one_message():
    content = [{"type": "text", "text": "Để mình tra."},
               {"type": "tool_use", "id": "a", "name": "get_issue", "input": {"issue_key": "SHOP-101"}},
               {"type": "tool_use", "id": "b", "name": "get_issue", "input": {"issue_key": "SHOP-999"}}]
    message = api_request.tool_results(content)
    assert message["role"] == "user"
    assert [(r["tool_use_id"], r["is_error"]) for r in message["content"]] == [("a", False), ("b", True)]


def test_labels_are_reachable_and_grading_catches_mistakes():
    cases = json.loads(tool_choice_eval.CASES_FILE.read_text(encoding="utf-8"))
    assert len(cases) >= 20
    assert all(set(c["issues"]) <= set(issues.ISSUES) and bool(c["issues"]) == (c["tool"] != "none") for c in cases)
    one = {"question": "?", "tool": "get_issue", "issues": ["SHOP-101"]}

    def grade(tool, args):
        return tool_choice_eval.grade(one, {"tool": tool, "arguments_json": args})[:2]
    assert grade("get_issue", '{"issue_key": "SHOP-101"}') == (True, True)
    assert grade("get_issue", '{"issue_key": "SHOP-102"}') == (True, False)
    assert grade("get_issue", '{"issue_key": "101"}') == (True, False)
    assert grade("get_issue", "không phải json") == (True, False)
    assert grade("none", "{}") == (False, False)


def test_report_marks_below_threshold_as_failed():
    cases = json.loads(tool_choice_eval.CASES_FILE.read_text(encoding="utf-8"))
    rows = tool_choice_eval.evaluate(cases, ask=lambda *a, **k: {"tool": "none", "arguments_json": "{}"})
    passed, text = tool_choice_eval.report(rows)
    assert not passed and "CHƯA ĐẠT" in text


def test_mcp_config_is_read_only():
    server = json.loads((ROOT / ".mcp.json").read_text())["mcpServers"]["issues"]
    rules = json.loads((ROOT / ".claude" / "settings.json").read_text())["permissions"]
    assert server["env"]["AIM_ISSUES_SCOPE"] == "read"
    assert "mcp__issues__delete_issue" in rules["deny"] and "mcp__issues__add_comment" in rules["ask"]
