#!/usr/bin/env python3
"""A06: PreToolUse hook chặn lệnh phá huỷ. Đây là lưới an toàn, không thay cho sandbox."""
import json
import re
import shlex
import sys


def reason_to_block(command):
    for part in re.split(r"&&|\|\||[;|\n&]", command):
        try:
            words = shlex.split(part)
        except ValueError:
            words = part.split()
        names = [w.rsplit("/", 1)[-1] for w in words]
        if "rm" in names:
            flags = [w for w in words[names.index("rm") + 1:] if w.startswith("-")]
            short = "".join(f[1:] for f in flags if not f.startswith("--"))
            recursive = "r" in short.lower() or "--recursive" in flags
            if recursive and ("f" in short or "--force" in flags):
                return "rm đệ quy kèm force bị chặn. Xoá từng file cụ thể hoặc nhờ người dùng."
        if "kubectl" in names and "delete" in names:
            namespace = re.search(r"(?:-n|--namespace)[ =]?(\S+)", part)
            if not namespace or namespace[1] != "qa":
                return "kubectl delete chỉ được phép ở namespace qa."
        if "git" in names and "push" in names and any(
                w == "-f" or w.startswith("--force") or w.startswith("+") for w in words):
            return "git push force bị chặn."
    return None


def main():
    event = json.load(sys.stdin)
    reason = reason_to_block(event.get("tool_input", {}).get("command", ""))
    if reason:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                                 "permissionDecisionReason": reason}}, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Exception as err:  # hook hỏng thì chặn, không cho qua
        print(f"guard.py lỗi: {err}", file=sys.stderr)
        sys.exit(2)
