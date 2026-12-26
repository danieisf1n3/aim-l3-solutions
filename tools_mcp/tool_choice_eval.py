"""DoD G3 mục 4: đo độ chính xác khi chọn tool trên bộ có nhãn. Chạy: python -m tools_mcp.tool_choice_eval"""
import json

from common import llm
from tools_mcp.host import TOOLS

CASES = [
    ("SHOP-101 đang ở trạng thái nào?", "get_issue"), ("Ai đang làm SHOP-103?", "get_issue"),
    ("Cho xem chi tiết SHOP-102", "get_issue"), ("Có issue nào về mã giảm giá không?", "search_issues"),
    ("Liệt kê issue đang Open", "search_issues"), ("Tìm lỗi liên quan email", "search_issues"),
    ("Issue nào nói về báo cáo chậm?", "search_issues"), ("Thời tiết hôm nay thế nào?", "none"),
    ("Viết giúp email xin nghỉ", "none"), ("SHOP nghĩa là gì trong tiếng Việt?", "none"),
]
SCHEMA = {"type": "object", "additionalProperties": False, "required": ["tool", "arguments_json"],
          "properties": {"tool": {"enum": ["get_issue", "search_issues", "none"]},
                         "arguments_json": {"type": "string"}}}


def main():
    offered = {n: {"description": t["description"], "input_schema": t["input_schema"]}
               for n, t in TOOLS.items() if t["policy"] != "deny"}
    system = ("Chọn tool phù hợp cho câu hỏi, hoặc none nếu không tool nào hợp. arguments_json là chuỗi JSON của "
              "tham số.\n" + json.dumps(offered, ensure_ascii=False))
    right = 0
    for question, expected in CASES:
        got = llm.ask(system, question, schema=SCHEMA).get("tool")
        right += got == expected
        print("đúng" if got == expected else "SAI ", question, "->", got)
    print(f"Độ chính xác: {right}/{len(CASES)}")


if __name__ == "__main__":
    main()
