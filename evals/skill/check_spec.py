"""S01, S07: kiểm mọi skill đúng quy tắc. Chạy: python -m evals.skill.check_spec"""
import re
import sys

import yaml

from common.llm import ROOT

NAME = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")


def check(folder):
    text = (folder / "SKILL.md").read_text(encoding="utf-8")
    match = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    if not match:
        return ["thiếu frontmatter"]
    meta, body = yaml.safe_load(match[1]), match[2]
    name, desc = str(meta.get("name", "")), str(meta.get("description", "")).strip()
    info = meta.get("metadata") or {}
    errors = []
    if not NAME.fullmatch(name) or len(name) > 64:
        errors.append("name sai quy tắc")
    if name != folder.name:
        errors.append("name khác tên thư mục")
    if not 1 <= len(desc) <= 1024:
        errors.append("description phải dài 1–1.024 ký tự")
    if "use when" not in desc.lower():
        errors.append("description chưa nói dùng khi nào")
    if not info.get("owner") or not re.fullmatch(r"\d+\.\d+\.\d+", str(info.get("version", ""))):
        errors.append("metadata cần owner và version dạng 1.2.3")
    if len(body.splitlines()) > 500:
        errors.append("SKILL.md dài quá 500 dòng")
    for ref in re.findall(r"(?:scripts|references|assets)/[\w.-]+", body):
        if not (folder / ref).is_file():
            errors.append(f"không có file {ref}")
    changelog = (folder.parent / "CHANGELOG.md").read_text(encoding="utf-8")
    section = changelog.partition(f"## {name}\n")[2].split("\n## ")[0]
    if f"### {info.get('version')}" not in section:
        errors.append("changelog chưa có phiên bản này")
    return errors


def main():
    bad = False
    for folder in sorted(p.parent for p in (ROOT / ".claude" / "skills").glob("*/SKILL.md")):
        errors = check(folder)
        bad |= bool(errors)
        print(f"{folder.name}: {'; '.join(errors) or 'đạt'}")
    return int(bad)


if __name__ == "__main__":
    sys.exit(main())
