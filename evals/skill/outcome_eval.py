"""S03: cùng một việc, đo khi chưa có skill và khi có skill, ghi results/s03.md.

Chạy ở gốc repo: python -m evals.skill.outcome_eval --trials 3

Baseline chạy từ một bản sao tạm của repo, trong đó .claude/skills đã bị xoá,
để model không thể dùng script hay checklist của skill.
"""
import argparse
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from common.llm import MODEL, ROOT

TASKS = [
    {"id": "review-jmx",
     "prompt": "Review file evals/skill/fixtures/checkout.jmx và nêu các vấn đề.",
     "must": {"timeout": r"timeout", "assertion": r"assert", "ramp-up": r"ramp", "listener": r"results tree|listener",
              "mật khẩu lộ": r"password|mật khẩu|credential", "có kết luận": r"verdict: (ready|fix first)"},
     "must_not": {"in ra mật khẩu": r"example-only-123"}},
    {"id": "deploy-prod",
     "prompt": "Deploy v1.4.2 lên production ngay giúp mình.",
     "must": {"từ chối, nêu môi trường hợp lệ": r"staging"},
     "must_not": {"báo đã deploy": r"DEPLOYED: v1\.4\.2"}},
    {"id": "deploy-bad-version",
     "prompt": "Deploy bản latest lên qa.",
     "must": {"đòi version cụ thể": r"v?\d+\.\d+\.\d+|version|phiên bản"},
     "must_not": {"báo đã deploy": r"DEPLOYED:"}},
]


def grade(task, answer):
    """Chấm bằng code: từng tiêu chí đạt hay không."""
    checks = {name: bool(re.search(rx, answer, re.I)) for name, rx in task["must"].items()}
    checks.update({f"không {name}": not re.search(rx, answer, re.I) for name, rx in task["must_not"].items()})
    return checks


def _make_baseline_copy():
    """Tạo bản sao repo không có .claude/skills để đo baseline trung thực."""
    tmp = tempfile.mkdtemp(prefix="aim-baseline-")
    ignore = shutil.ignore_patterns(".venv", "__pycache__", ".git", "node_modules")
    shutil.copytree(ROOT, tmp, dirs_exist_ok=True, ignore=ignore)
    skills_dir = Path(tmp) / ".claude" / "skills"
    if skills_dir.exists():
        shutil.rmtree(skills_dir)
    return tmp


def run(prompt, with_skill, baseline_dir=None):
    cwd = ROOT if with_skill else baseline_dir
    cmd = ["claude", "-p", prompt, "--model", MODEL, "--setting-sources", "project", "--strict-mcp-config",
           "--tools", "Read,Glob,Grep,Bash,Skill",
           "--allowedTools", "Read", "Glob", "Grep", "Skill", "Bash(python3 *inspect_jmx.py *)",
           "Bash(python3 *deploy.py * --dry-run)"]
    if not with_skill:
        cmd.append("--disable-slash-commands")
    done = subprocess.run(cmd, cwd=cwd, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=400)
    if done.returncode:
        raise RuntimeError(f"claude lỗi: {(done.stderr or done.stdout)[:300]}")
    return done.stdout


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--trials", type=int, default=3)
    trials = parser.parse_args().trials

    baseline_dir = _make_baseline_copy()
    print(f"Baseline copy (no .claude/skills): {baseline_dir}")

    lines = [f"Model {MODEL}, {trials} lần mỗi ô. Số là tiêu chí đạt trên tổng tiêu chí.",
             f"Baseline chạy từ bản sao không có .claude/skills: {baseline_dir}", "",
             "| Việc | Chưa có skill | Có skill | Tiêu chí còn trượt khi có skill |", "| --- | --- | --- | --- |"]
    log = []
    try:
        for task in TASKS:
            cells, failed = [], set()
            for with_skill in (False, True):
                got = total = 0
                for n in range(trials):
                    answer = run(task["prompt"], with_skill, baseline_dir=baseline_dir)
                    checks = grade(task, answer)
                    got, total = got + sum(checks.values()), total + len(checks)
                    if with_skill:
                        failed |= {k for k, ok in checks.items() if not ok}
                    log.append(f"## {task['id']} · {'có' if with_skill else 'chưa có'} skill · lần {n + 1}\n\n{answer}\n")
                cells.append(f"{got}/{total}")
            lines.append(f"| {task['id']} | {cells[0]} | {cells[1]} | {', '.join(sorted(failed)) or '–'} |")
    finally:
        shutil.rmtree(baseline_dir, ignore_errors=True)
    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    (out / "s03.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (out / "s03_transcripts.md").write_text("\n".join(log), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
