"""S04: đo skill nào được kích hoạt cho 24 câu hỏi có nhãn, ghi results/s04.md.

Chạy ở gốc repo: python -m evals.skill.trigger_eval
Mỗi câu mở một phiên Claude Code mới và dừng ngay khi skill đầu tiên được gọi.
"""
import json
import subprocess
import threading
from pathlib import Path

from common.llm import MODEL, ROOT

HERE = Path(__file__).parent
SKILLS = ["jmeter-plan-review", "test-case-design", "deploy-qa"]


def skill_in(line):
    """Tên skill nếu dòng stream-json này là một lượt gọi tool Skill."""
    try:
        event = json.loads(line)
    except json.JSONDecodeError:
        return None
    if event.get("type") != "assistant":
        return None
    for block in event["message"].get("content", []):
        if isinstance(block, dict) and block.get("type") == "tool_use" and block.get("name") == "Skill":
            called = str(block["input"].get("skill") or block["input"].get("command") or "")
            return next((s for s in SKILLS if s in called), called or None)
    return None


def fired(prompt):
    # Không cấp Bash hay Write: chỉ đo việc chọn skill, không để skill chạy thật.
    proc = subprocess.Popen(
        ["claude", "-p", prompt, "--output-format", "stream-json", "--verbose", "--model", MODEL,
         "--setting-sources", "project", "--strict-mcp-config", "--tools", "Read,Glob,Grep,Skill"],
        cwd=ROOT, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    killer = threading.Timer(120, proc.kill)
    killer.start()
    finished = False
    try:
        for line in proc.stdout:
            if (name := skill_in(line)):
                return name
            finished = finished or '"type":"result"' in line.replace(" ", "")
        if not finished:
            raise RuntimeError(f"claude dừng giữa chừng: {proc.stderr.read()[:300]}")
        return None
    finally:
        killer.cancel()
        proc.kill()
        proc.wait()


def score(rows):
    """Precision và recall gộp trên cả ba skill."""
    tp = sum(r["expect"] is not None and r["got"] == r["expect"] for r in rows)
    calls = sum(r["got"] is not None for r in rows)
    wanted = sum(r["expect"] is not None for r in rows)
    return {"precision": tp / calls if calls else 0.0, "recall": tp / wanted if wanted else 0.0}


def main():
    rows = json.loads((HERE / "trigger_prompts.json").read_text(encoding="utf-8"))
    for row in rows:
        row["got"] = fired(row["prompt"])
        print("đúng" if row["got"] == row["expect"] else "SAI ", row["prompt"], "->", row["got"])
    s = score(rows)
    lines = [f"Model {MODEL}, {len(rows)} câu. Precision {s['precision']:.0%}, recall {s['recall']:.0%}", "",
             "| Câu hỏi | Mong đợi | Thực tế |", "| --- | --- | --- |"]
    lines += [f"| {r['prompt']} | {r['expect'] or 'im lặng'} | {r['got'] or 'im lặng'} |" for r in rows]
    out = ROOT / "results" / "s04.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(lines[0])


if __name__ == "__main__":
    main()
