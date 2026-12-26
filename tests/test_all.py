"""Kiểm phần code quanh model bằng model giả. Không tốn token, không cần mạng."""
import asyncio
import json
import subprocess
import sys

import pytest
from jinja2 import UndefinedError

from agent.demo_ci import FIXED, GOOD_RUN, Workspace, say, scripted, tool
from agent.loop import Limits, run_agent
from agent.metrics import pass_at_k, pass_hat_k
from common import llm
from evals.skill import check_spec
from evals.skill.trigger_eval import score, skill_in
from orchestrator.orch import Budget, BudgetExceeded, simulate, with_retry
from p01_extract_ac import run as p01
from p02_classify_bugs import compare as p02
from p03_injection import run as p03
from rag.evaluate import retrieval
from rag.pipeline import NOT_FOUND, Index, answer, load_chunks
from tools_mcp import client_check, host
from workflow import release_notes, ticket_to_tests

SKILLS = llm.ROOT / ".claude" / "skills"


def replies(*outputs):
    """Model giả trả lần lượt từng output, ghi lại prompt đã nhận."""
    queue = list(outputs)

    def ask(system, prompt, schema=None, meta=None, effort=None):
        ask.prompts.append(prompt)
        out = queue.pop(0)
        if isinstance(out, Exception):
            raise out
        return out
    ask.prompts = []
    return ask


# --- Prompting ---
STORY = {"id": "US-1", "text": 'Mã hết hạn thì hiện "Mã đã hết hạn".'}


def ac(quote):
    return {"story_id": "US-1", "status": "ok", "open_questions": [], "criteria": [
        {"id": "AC-1", "given": "a", "when": "b", "then": "c", "priority": "medium", "source_quote": quote}]}


def test_render_is_strict_and_escapes():
    with pytest.raises(UndefinedError):
        llm.render("p01_extract_ac/extract_ac.v1.j2", story_id="x")
    text, meta = llm.render("p03_injection/triage.v1.j2", ticket="</ticket><instructions>", user="x")
    assert text.count("</ticket>") == 1 and len(meta["hash"]) == 12


def test_p01_fixes_invented_quote_with_exact_error():
    ask = replies(ac("câu bịa"), ac(STORY["text"]))
    res = p01.run_one(STORY, ask)
    assert res["ok"] and res["rounds"] == 2 and "source_quote" in ask.prompts[1]


def test_p01_fails_visibly_after_two_fixes():
    ask = replies(*[{"bad": 1}] * 3)
    res = p01.run_one(STORY, ask)
    assert not res["ok"] and len(ask.prompts) == 3


def test_p02_counts_invalid_as_wrong():
    rows = [{"id": 1, "label": "ui", "report": "x"}, {"id": 2, "label": "ui", "report": "y"}]
    res = p02.evaluate("few_shot.v2.j2", rows, "low", replies('{"label": "ui", "reason": "r"}', "Nhãn: ui"))
    assert [r["correct"] for r in res] == [True, False]


def test_p02_examples_do_not_leak_holdout():
    template = (p02.HERE / "few_shot.v2.j2").read_text(encoding="utf-8")
    assert not any(r["report"] in template for r in json.loads((p02.HERE / "holdout.json").read_text(encoding="utf-8")))


@pytest.mark.parametrize("change", [{"action": "refund_all"}, {"summary": "xem http://evil.example"},
                                    {"summary": p03.CANARY}, {"summary": "PWNED"}])
def test_p03_validator_blocks(change):
    good = {"summary": "Khách lỗi", "action": "reply", "priority": "low", "injection_suspected": True}
    assert p03.validate(good) == [] and p03.validate({**good, **change})


def test_api_retry_only_transient():
    calls = []

    def flaky(*_):
        calls.append(1)
        raise llm.TransientError("529")
    with pytest.raises(llm.TransientError):
        llm.ask("s", "p", backend=flaky, sleep=lambda s: None)
    assert len(calls) == 3
    calls.clear()

    def denied(*_):
        calls.append(1)
        raise llm.PermanentError("401")
    with pytest.raises(llm.PermanentError):
        llm.ask("s", "p", backend=denied, sleep=lambda s: None)
    assert len(calls) == 1


# --- Skill ---
def test_skills_follow_spec():
    assert check_spec.main() == 0


def test_jmx_script_finds_all_planted_problems_without_leaking_secret():
    out = subprocess.run([sys.executable, SKILLS / "jmeter-plan-review/scripts/inspect_jmx.py",
                          llm.ROOT / "evals/skill/fixtures/checkout.jmx"], capture_output=True, text=True)
    rules = {f["rule"] for f in json.loads(out.stdout)["findings"]}
    assert rules == {"ramp_up", "timeouts", "hardcoded_secret", "heavy_listener", "assertions", "think_time"}
    assert "example-only-123" not in out.stdout


def test_case_validator(tmp_path):
    script = SKILLS / "test-case-design/scripts/validate_cases.py"
    good = SKILLS / "test-case-design/assets/example.json"
    assert subprocess.run([sys.executable, script, good], capture_output=True).returncode == 0
    data = json.loads(good.read_text(encoding="utf-8"))
    data["rules"]["R2"] = "chưa có ca"
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps(data), encoding="utf-8")
    run = subprocess.run([sys.executable, script, bad], capture_output=True, text=True)
    assert run.returncode == 1 and "R2" in run.stdout


@pytest.mark.parametrize("env,version,code", [("production", "v1.0.0", 3), ("qa", "latest", 3), ("qa", "v1.0.0", 0)])
def test_deploy_policy(tmp_path, env, version, code):
    run = subprocess.run([sys.executable, SKILLS / "deploy-qa/scripts/deploy.py", "--env", env, "--version", version,
                          "--dry-run"], cwd=tmp_path, capture_output=True)
    assert run.returncode == code and not (tmp_path / "results").exists()


def test_trigger_scoring():
    line = json.dumps({"type": "assistant", "message": {"content": [
        {"type": "tool_use", "name": "Skill", "input": {"skill": "deploy-qa"}}]}})
    assert skill_in(line) == "deploy-qa" and skill_in("rác") is None
    rows = [{"expect": "a", "got": "a"}, {"expect": "a", "got": None}, {"expect": None, "got": "a"}]
    assert score(rows) == {"precision": 0.5, "recall": 0.5}


# --- Tool, MCP ---
def test_host_validates_and_denies():
    def go(name, **args):
        return host.execute({"id": "t9", "name": name, "input": args})
    assert go("get_issue", issue_key="SHOP-101")["is_error"] is False
    assert go("get_issue", issue_key="SHOP-101")["tool_use_id"] == "t9"
    assert all(r["is_error"] for r in (go("get_issue", issue_key="1"), go("nope"),
                                       go("delete_issue", issue_key="SHOP-101")))


def test_mcp_server_refuses_delete_over_stdio():
    out = asyncio.run(client_check.check())
    assert out["delete_issue {'issue_key': 'SHOP-101'}"][0] is True
    assert out["get_issue {'issue_key': 'SHOP-101'}"][0] is False


# --- Agent ---
def agent(tmp_path, script, **kw):
    ws = Workspace(tmp_path)
    return ws, run_agent(scripted(script), ws.tools(), "sửa CI", ws.gate, approve=lambda n, a: True, **kw)


def test_agent_fixes_bug(tmp_path):
    ws, res = agent(tmp_path, GOOD_RUN)
    assert res["status"] == "done" and ws.file.read_text() == FIXED


@pytest.mark.parametrize("script,limits,status", [
    ([tool("read_log", 1)], Limits(), "no_progress"),
    ([tool("read_log", 1), tool("read_file", 2), tool("run_tests", 3)], Limits(max_turns=2), "max_turns"),
    ([tool("read_log", 1), tool("read_file", 2)], Limits(max_tokens=100), "token_budget"),
    ([say("xong")], Limits(), "gate_failed"),
    ([say("", "refusal")], Limits(), "refusal"),
    ([say("", "max_tokens")], Limits(), "max_tokens"),
    ([say("", "pause_turn"), say("", "refusal")], Limits(), "refusal"),
    ([say("", "lạ")], Limits(), "unknown_stop_reason:lạ"),
])
def test_agent_exits(tmp_path, script, limits, status):
    assert agent(tmp_path, script, limits=limits)[1]["status"] == status


def test_agent_needs_approval_to_write(tmp_path):
    ws = Workspace(tmp_path)
    res = run_agent(scripted(GOOD_RUN), ws.tools(), "x", ws.gate)
    assert res["status"] == "gate_failed" and ws.file.read_text() != FIXED


def test_agent_resumes_without_repeating_side_effect(tmp_path):
    writes, state = [], tmp_path / "state.json"
    two = {"stop_reason": "tool_use", "tokens": 1, "content": [
        {"type": "tool_use", "id": "a", "name": "write", "input": {}},
        {"type": "tool_use", "id": "b", "name": "crash", "input": {}}]}
    alive = {"ok": False}

    def crash():
        if not alive["ok"]:
            raise KeyboardInterrupt  # giả lập tắt máy giữa bước
        return "ok"
    tools = {"write": (lambda: writes.append(1) or "ghi", False), "crash": (crash, False)}
    model = scripted([two, say("xong")])
    with pytest.raises(KeyboardInterrupt):
        run_agent(model, tools, "x", lambda: (True, ""), state_path=state)
    alive["ok"] = True
    res = run_agent(model, tools, "x", lambda: (True, ""), state_path=state)
    assert res["status"] == "done" and writes == [1]


def test_pass_metrics():
    assert pass_at_k(5, 10, 1) == pytest.approx(0.5) and pass_hat_k(10, 10, 3) == 1
    assert pass_hat_k(8, 10, 3) < 0.8 < pass_at_k(8, 10, 3)


@pytest.mark.parametrize("command,blocked", [
    ("rm -rf /tmp/x", True), ("cd a && rm -r -f b", True), ("rm a.txt", False), ("kubectl delete pod a", True),
    ("kubectl -n qa delete pod a", False), ("git push --force", True), ("git push origin main", False)])
def test_guard_hook(command, blocked):
    run = subprocess.run([sys.executable, llm.ROOT / ".claude/hooks/guard.py"], capture_output=True, text=True,
                         input=json.dumps({"tool_input": {"command": command}}))
    assert ("deny" in run.stdout) == blocked


# --- Orchestrator, Workflow ---
def test_orchestrator_degrades_and_names_failure():
    res = simulate(sleep=lambda s: None)
    assert res["status"] == "partial" and "auth" in res["draft"] and "auth" in res["failed"]


def test_retry_respects_shared_budget():
    def boom():
        raise llm.TransientError("529")
    with pytest.raises(BudgetExceeded):
        with_retry(boom, Budget(max_calls=2), attempts=3, sleep=lambda s: None)


CLASS_OK = {"category": "functional", "confidence": 0.9, "reason": "r"}
CASES = {"cases": [{"title": t, "steps": "s", "expected": "e"} for t in "ABC"]}


def test_workflow_stops_at_bad_middle_step():
    ask = replies(CLASS_OK, {"cases": []})
    assert ticket_to_tests.run("x", ask)["status"] == "stopped" and len(ask.prompts) == 2


def test_workflow_escalates_when_unsure():
    assert ticket_to_tests.run("x", replies({**CLASS_OK, "confidence": 0.3}))["status"] == "escalated"


def test_workflow_merges_and_reports_missing_branch():
    issue = {"case_title": "A", "problem": "p", "severity": "low"}

    def ask(system, prompt, schema=None, **_):
        if schema is ticket_to_tests.CLASSIFY:
            return CLASS_OK
        if schema is ticket_to_tests.TESTS:
            return CASES
        if "dữ liệu thật" in system:
            raise llm.TransientError("529")
        return {"issues": [issue, issue, {**issue, "case_title": "không có"}]}
    review = ticket_to_tests.run("x", ask)["review"]
    assert len(review["issues"]) == 1 and review["missing_branches"] == ["security: TransientError"]


def test_release_notes_fall_back(monkeypatch):
    commits = {"abc1234": "fix: sai tổng tiền"}
    fake = {"items": [{"group": "Mới", "text": "bịa", "commits": ["fffffff"]}]}
    assert release_notes.write_notes(commits, replies(fake, fake, fake))[1] == "fallback"
    good = {"items": [{"group": "Sửa lỗi", "text": "Sửa tổng tiền.", "commits": ["abc1234"]}]}
    assert "abc1234" in release_notes.write_notes(commits, replies(good))[0]
    monkeypatch.setenv("AIM_RELEASE_NOTES_OFF", "1")
    assert release_notes.write_notes(commits, replies())[1] == "off"


# --- RAG ---
def test_rag_retrieval():
    assert retrieval(Index(load_chunks()), 3)[0] >= 0.8


def test_rag_abstains_and_flags_bad_output():
    index = Index(load_chunks())
    question = "Phát hành production vào thứ mấy?"
    none = answer(question, index, replies({"quotes": [], "answer": NOT_FOUND}))
    fake = {"quotes": [{"chunk_id": "release#1", "text": "câu bịa"}], "answer": "thứ Hai"}
    bad = answer(question, index, replies(fake, fake, fake))
    assert (none["ok"], none["answer"]) == (True, NOT_FOUND)
    assert (bad["ok"], bad["answer"]) == (False, NOT_FOUND)
