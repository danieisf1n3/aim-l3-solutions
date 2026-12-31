"""T01: host kiểm tên tool, tham số và quyền trước khi chạy. Chạy: python -m tools_mcp.host"""
import json

from jsonschema import Draft202012Validator

from tools_mcp import issues

TOOLS = {
    "get_issue": {
        "description": "Lấy trạng thái, tiêu đề và người phụ trách của MỘT issue khi đã biết mã. "
                       "Chưa biết mã thì dùng search_issues.",
        "input_schema": {"type": "object", "additionalProperties": False, "required": ["issue_key"],
                         "properties": {"issue_key": {"type": "string", "pattern": "^SHOP-[0-9]+$",
                                                      "description": "Mã issue, ví dụ SHOP-101"}}},
        "run": issues.get_issue, "policy": "allow"},
    "search_issues": {
        "description": "Tìm issue theo từ khoá trong mã, tiêu đề và trạng thái. Trả tối đa limit kết quả.",
        "input_schema": {"type": "object", "additionalProperties": False, "required": ["query"],
                         "properties": {"query": {"type": "string", "minLength": 2},
                                        "limit": {"type": "integer", "minimum": 1, "maximum": 20}}},
        "run": issues.search_issues, "policy": "allow"},
    "add_comment": {
        "description": "Thêm một bình luận vào issue đã biết mã. Người dùng phải duyệt từng lần. "
                       "Thử lại cùng một bình luận thì giữ nguyên idempotency_key.",
        "input_schema": {"type": "object", "additionalProperties": False,
                         "required": ["issue_key", "body", "idempotency_key"],
                         "properties": {"issue_key": {"type": "string", "pattern": "^SHOP-[0-9]+$",
                                                      "description": "Mã issue, ví dụ SHOP-101"},
                                        "body": {"type": "string", "minLength": 1, "maxLength": 1000},
                                        "idempotency_key": {"type": "string", "pattern": "^[a-z0-9-]+$",
                                                            "minLength": 4, "maxLength": 64,
                                                            "description": "Khoá chống ghi trùng, ví dụ "
                                                                           "shop-101-note-1"}}},
        "run": issues.add_comment, "policy": "ask"},
    "delete_issue": {
        "description": "Xoá vĩnh viễn một issue.",
        "input_schema": {"type": "object", "additionalProperties": False, "required": ["issue_key"],
                         "properties": {"issue_key": {"type": "string"}}},
        "run": None, "policy": "deny"},
}


def offered():
    """Tool đưa cho model: bỏ hẳn tool bị deny để model không thấy thứ nó không được dùng."""
    return {name: tool for name, tool in TOOLS.items() if tool["policy"] != "deny"}


def result(call, content, is_error=False):
    text = content if isinstance(content, str) else json.dumps(content, ensure_ascii=False)
    return {"type": "tool_result", "tool_use_id": call["id"], "content": text, "is_error": is_error}


def execute(call, approve=lambda call: False):
    """Một tool_use vào, một tool_result cùng id ra. Mọi lỗi đều là is_error kèm cách sửa."""
    tool = TOOLS.get(call["name"])
    if tool is None:
        return result(call, f"Không có tool {call['name']}. Các tool hiện có: {', '.join(offered())}.", True)
    if tool["policy"] == "deny":
        return result(call, f"Bị từ chối: {call['name']} không được phép ở kết nối chỉ đọc. Đừng gọi lại.", True)
    problems = [f"{'/'.join(map(str, e.path)) or 'input'}: {e.message}"
                for e in Draft202012Validator(tool["input_schema"]).iter_errors(call["input"])]
    if problems:
        return result(call, "Tham số sai. " + "; ".join(problems), True)
    if tool["policy"] == "ask" and not approve(call):
        return result(call, "Người dùng không duyệt lượt gọi này.", True)
    try:
        return result(call, tool["run"](**call["input"]))
    except LookupError as err:
        return result(call, str(err.args[0]), True)


def main():
    calls = [{"id": "t1", "name": "get_issue", "input": {"issue_key": "SHOP-101"}},
             {"id": "t2", "name": "get_issue", "input": {"issue_key": "101"}},
             {"id": "t3", "name": "get_issue", "input": {"issue_key": "SHOP-999"}},
             {"id": "t4", "name": "delete_issue", "input": {"issue_key": "SHOP-101"}}]
    comment = {"name": "add_comment", "input": {"issue_key": "SHOP-101", "body": "Đã tái hiện được lỗi",
                                                "idempotency_key": "shop-101-note-1"}}
    steps = [("", call, False) for call in calls]
    steps += [(" (người dùng từ chối)", {"id": "t5", **comment}, False),
              (" (người dùng duyệt)", {"id": "t6", **comment}, True),
              (" (gọi lại cùng key, không ghi trùng)", {"id": "t7", **comment}, True)]
    for note, call, approved in steps:
        print(f"GỌI{note} ", json.dumps(call, ensure_ascii=False))
        print("TRẢ ", json.dumps(execute(call, approve=lambda _: approved), ensure_ascii=False))
    print("Số bình luận đã ghi:", len(issues.COMMENTS))


if __name__ == "__main__":
    main()
