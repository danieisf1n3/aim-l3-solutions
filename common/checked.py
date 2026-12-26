"""Gọi model rồi kiểm bằng code. Sai schema: gửi lại đúng lỗi, tối đa 2 lần, sau đó fail rõ ràng."""
from jsonschema import Draft202012Validator

from common import llm


def ask_checked(system, prompt, schema, business_rules=lambda out: [], meta=None, ask=None):
    ask = ask or llm.ask
    current, errors = prompt, []
    for round_no in range(3):  # 1 lần đầu + tối đa 2 lần sửa
        out = ask(system, current, schema=schema, meta={**(meta or {}), "round": round_no})
        errors = [f"{'/'.join(map(str, e.path)) or '(gốc)'}: {e.message}"
                  for e in Draft202012Validator(schema).iter_errors(out)]
        if not errors:
            errors = business_rules(out)
        if not errors:
            return {"ok": True, "output": out, "rounds": round_no + 1, "errors": []}
        current = (f"{prompt}\n\n<validation_error>\n" + "\n".join(errors) +
                   "\n</validation_error>\nOutput trước bị từ chối vì các lỗi trên. Trả lại bản đã sửa.")
    return {"ok": False, "output": out, "rounds": 3, "errors": errors}
