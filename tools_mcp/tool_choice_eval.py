"""DoD G3 mục 4: đo chọn tool và tham số trên bộ có nhãn, ghi results/tool_choice.md.

Chạy: python -m tools_mcp.tool_choice_eval
Tool đúng: trùng nhãn. Tham số đúng: qua được host và kết quả tool có đúng issue mong đợi.
"""
import hashlib
import json
import sys
from pathlib import Path

from common import llm
from tools_mcp import host

CASES_FILE = Path(__file__).parent / "tool_choice_cases.json"
# Ngưỡng tự đề xuất, cần mentor chốt.
TOOL_MIN, ARGS_MIN = 0.95, 0.90
READ_TOOLS = ("get_issue", "search_issues")
SCHEMA = {"type": "object", "additionalProperties": False, "required": ["tool", "arguments_json"],
          "properties": {"tool": {"enum": [*READ_TOOLS, "none"]}, "arguments_json": {"type": "string"}}}


def grade(case, reply):
    """Trả (tool đúng?, tham số đúng?, ghi chú). Tham số là None khi ca này không cần tool."""
    tool = reply.get("tool")
    tool_ok = tool == case["tool"]
    if case["tool"] == "none":
        return tool_ok, None, "" if tool_ok else f"gọi thừa {tool}"
    if not tool_ok:
        return False, False, f"chọn {tool}"
    try:
        args = json.loads(reply["arguments_json"])
    except (KeyError, TypeError, json.JSONDecodeError):
        return True, False, "tham số không phải JSON"
    out = host.execute({"id": "eval", "name": tool, "input": args})
    if out["is_error"]:
        return True, False, out["content"]
    data = json.loads(out["content"])
    found = {data["key"]} if tool == "get_issue" else {item["key"] for item in data["items"]}
    ok = set(case["issues"]) == found
    return True, ok, "" if ok else f"{json.dumps(args, ensure_ascii=False)} ra {sorted(found)}"


def evaluate(cases, ask=None):
    ask = ask or llm.ask
    tools = {n: {"description": t["description"], "input_schema": t["input_schema"]}
             for n, t in host.offered().items() if n in READ_TOOLS}
    system = ("Chọn tool phù hợp cho câu hỏi, hoặc none nếu không tool nào hợp. arguments_json là chuỗi JSON "
              "của tham số, để {} khi chọn none.\n" + json.dumps(tools, ensure_ascii=False))
    rows = []
    for case in cases:
        reply = ask(system, case["question"], schema=SCHEMA, meta={"eval": "tool_choice"})
        tool_ok, args_ok, note = grade(case, reply)
        rows.append({**case, "got": reply.get("tool"), "tool_ok": tool_ok, "args_ok": args_ok, "note": note})
    return rows


def report(rows, digest=""):
    with_args = [r for r in rows if r["args_ok"] is not None]
    tool_right, args_right = sum(r["tool_ok"] for r in rows), sum(r["args_ok"] for r in with_args)
    passed = tool_right / len(rows) >= TOOL_MIN and args_right / len(with_args) >= ARGS_MIN
    mark = {True: "đúng", False: "SAI", None: "–"}
    lines = [f"Model {llm.MODEL}, effort {llm.EFFORT}, {len(rows)} câu, sha256 {digest}", "",
             "| Chỉ số | Kết quả | Ngưỡng đề xuất |", "| --- | --- | --- |",
             f"| Chọn đúng tool | {tool_right}/{len(rows)} ({tool_right / len(rows):.0%}) | {TOOL_MIN:.0%} |",
             f"| Đúng tham số | {args_right}/{len(with_args)} ({args_right / len(with_args):.0%}) | {ARGS_MIN:.0%} |",
             "", f"Kết luận: {'ĐẠT' if passed else 'CHƯA ĐẠT'}", "",
             "| Câu hỏi | Mong đợi | Thực tế | Tool | Tham số | Ghi chú |", "| --- | --- | --- | --- | --- | --- |"]
    lines += [f"| {r['question']} | {r['tool']} | {r['got']} | {mark[r['tool_ok']]} | {mark[r['args_ok']]} "
              f"| {r['note'].replace('|', '/')} |" for r in rows]
    return passed, "\n".join(lines) + "\n"


def main():
    raw = CASES_FILE.read_bytes()
    passed, text = report(evaluate(json.loads(raw)), hashlib.sha256(raw).hexdigest()[:12])
    (llm.ROOT / "results" / "tool_choice.md").write_text(text, encoding="utf-8")
    print(text)
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
