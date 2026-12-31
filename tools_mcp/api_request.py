"""DoD G3 mục 7: request gọi thẳng Messages API, tool_choice auto kèm strict tool use.

In request, không gọi mạng: python -m tools_mcp.api_request
Gọi thật, cần ANTHROPIC_API_KEY và AIM_API_MODEL: python -m tools_mcp.api_request --live
"""
import argparse
import json
import os
import urllib.error
import urllib.request

from tools_mcp import host

# strict chỉ nhận một phần JSON Schema: minimum, maximum bị trả lỗi 400.
# Luật bị bỏ ở đây, và minLength, maxLength (được nhận nhưng không ép), vẫn do host.execute kiểm lại.
UNSUPPORTED = {"minimum", "maximum"}
SYSTEM = ("Câu hỏi về trạng thái, người phụ trách hay nội dung issue thì gọi tool, không đoán. "
          "Câu hỏi không liên quan tới issue thì trả lời thẳng.")


def strict_schema(schema):
    if isinstance(schema, dict):
        return {k: strict_schema(v) for k, v in schema.items() if k not in UNSUPPORTED}
    return schema


def build_request(question, model, use_tools=True):
    return {"model": model, "max_tokens": 2000, "system": SYSTEM,
            "tools": [{"name": name, "description": tool["description"], "strict": True,
                       "input_schema": strict_schema(tool["input_schema"])}
                      for name, tool in host.offered().items()],
            # Không ép bằng any hay tên tool: một số model trả lỗi 400. Muốn model gọi tool thì nói trong SYSTEM.
            "tool_choice": {"type": "auto" if use_tools else "none"},
            "messages": [{"role": "user", "content": question}]}


def tool_results(content, approve=lambda call: False):
    """Mọi tool_use trong một lượt được trả về chung MỘT message, mỗi kết quả đúng id của nó."""
    return {"role": "user", "content": [host.execute(b, approve) for b in content if b["type"] == "tool_use"]}


def send(body):
    request = urllib.request.Request(
        "https://api.anthropic.com/v1/messages", data=json.dumps(body).encode(),
        headers={"x-api-key": os.environ["ANTHROPIC_API_KEY"], "anthropic-version": "2023-06-01",
                 "content-type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            return json.load(response)
    except urllib.error.HTTPError as err:
        raise SystemExit(f"API lỗi {err.code}: {err.read().decode()[:500]}") from None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--question", default="SHOP-101 và SHOP-102 đang ở trạng thái nào?")
    args = parser.parse_args()
    body = build_request(args.question, os.environ.get("AIM_API_MODEL", "<đặt AIM_API_MODEL>"))
    print("REQUEST", json.dumps(body, ensure_ascii=False, indent=2))
    if not args.live:
        return
    for _ in range(5):  # giới hạn cứng số lượt
        reply = send(body)
        print("REPLY", reply["stop_reason"], json.dumps(reply["content"], ensure_ascii=False))
        if reply["stop_reason"] != "tool_use":
            return
        results = tool_results(reply["content"])
        print("TOOL_RESULT", json.dumps(results, ensure_ascii=False))
        body["messages"] += [{"role": "assistant", "content": reply["content"]}, results]
    print("Dừng: hết 5 lượt")


if __name__ == "__main__":
    main()
