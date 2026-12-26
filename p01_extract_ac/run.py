"""P01: chạy prompt trên 6 story, kiểm schema và luật nghiệp vụ, ghi results/p01.json.

Chạy: python -m p01_extract_ac.run
"""
import json
from pathlib import Path

from common.checked import ask_checked
from common.llm import ROOT, render

HERE = Path(__file__).parent
SCHEMA = json.loads((HERE / "schema.json").read_text(encoding="utf-8"))


def _norm(text):
    return " ".join(text.split()).lower()


def business_rules(story):
    """Schema chỉ đảm bảo hình dạng. Các luật này kiểm phần sự thật."""
    def check(out):
        errors = []
        if out["story_id"] != story["id"]:
            errors.append(f"story_id phải là {story['id']}")
        if (out["status"] == "ok") != bool(out["criteria"]):
            errors.append("status ok phải có criteria, cannot_extract phải để criteria rỗng")
        if out["status"] == "cannot_extract" and not out["open_questions"]:
            errors.append("cannot_extract phải nêu open_questions")
        for i, c in enumerate(out["criteria"], 1):
            if c["id"] != f"AC-{i}":
                errors.append(f"criteria {i}: id phải là AC-{i}")
            if not c["source_quote"] or _norm(c["source_quote"]) not in _norm(story["text"]):
                errors.append(f"{c['id']}: source_quote không có nguyên văn trong story")
        return errors
    return check


def run_one(story, ask=None):
    prompt, meta = render("p01_extract_ac/extract_ac.v1.j2", story_id=story["id"], story=story["text"])
    system = (HERE / "system.txt").read_text(encoding="utf-8")
    return {"story": story, **ask_checked(system, prompt, SCHEMA, business_rules(story), meta, ask)}


def main():
    stories = json.loads((HERE / "stories.json").read_text(encoding="utf-8"))
    rows = [run_one(s) for s in stories]
    out = ROOT / "results" / "p01.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    good = sum(r["ok"] for r in rows)
    first = sum(r["ok"] and r["rounds"] == 1 for r in rows)
    print(f"Hợp lệ: {good}/{len(rows)} · hợp lệ ngay lần đầu: {first}/{len(rows)} · ghi {out}")


if __name__ == "__main__":
    main()
