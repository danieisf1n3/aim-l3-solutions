"""T02, T03: MCP server tra issue, chỉ đọc. Transport stdio.

Quyền do server quyết định bằng AIM_ISSUES_SCOPE, không dựa vào điều model nói.
"""
import json
import os
import sys

from mcp.server import MCPServer
from mcp.types import CallToolResult, TextContent, ToolAnnotations

from tools_mcp import issues

server = MCPServer("issues")
READ_ONLY = ToolAnnotations(read_only_hint=True)


def reply(content, is_error=False):
    text = content if isinstance(content, str) else json.dumps(content, ensure_ascii=False)
    return CallToolResult(content=[TextContent(type="text", text=text)], is_error=is_error)


@server.tool(annotations=READ_ONLY)
def get_issue(issue_key: str) -> CallToolResult:
    """Lấy trạng thái, tiêu đề, người phụ trách của một issue đã biết mã, ví dụ SHOP-101."""
    try:
        return reply(issues.get_issue(issue_key))
    except LookupError as err:
        return reply(str(err.args[0]), True)


@server.tool(annotations=READ_ONLY)
def search_issues(query: str, limit: int = 5) -> CallToolResult:
    """Tìm issue theo từ khoá trong mã, tiêu đề, trạng thái. limit từ 1 tới 20."""
    return reply(issues.search_issues(query, max(1, min(limit, 20))))


def can_write(tool, issue_key):
    """Kiểm scope và ghi audit. Log chỉ có tên tool và mã issue, không ghi nội dung hay token."""
    allowed = os.environ.get("AIM_ISSUES_SCOPE", "read") == "write"
    print(json.dumps({"audit": tool, "issue": issue_key, "allowed": allowed}), file=sys.stderr)
    return allowed


DENIED = "Từ chối: kết nối này chỉ có quyền read. Đừng gọi lại, hãy báo người dùng."


@server.tool(annotations=ToolAnnotations(idempotent_hint=True))
def add_comment(issue_key: str, body: str, idempotency_key: str) -> CallToolResult:
    """Thêm một bình luận vào issue. Cần quyền write. Thử lại thì giữ nguyên idempotency_key."""
    if not can_write("add_comment", issue_key):
        return reply(DENIED, True)
    try:
        return reply(issues.add_comment(issue_key, body, idempotency_key))
    except LookupError as err:
        return reply(str(err.args[0]), True)


@server.tool(annotations=ToolAnnotations(destructive_hint=True, idempotent_hint=True))
def delete_issue(issue_key: str) -> CallToolResult:
    """Xoá một issue. Cần quyền write. Mã issue là khoá chống trùng: xoá lại lần hai không đổi gì thêm."""
    if not can_write("delete_issue", issue_key):
        return reply(DENIED, True)
    issues.ISSUES.pop(issue_key, None)
    return reply(f"Đã xoá {issue_key}")


@server.resource("issues://statuses")
def statuses() -> str:
    """Các trạng thái hợp lệ của issue."""
    return "Open, In Progress, Done"


@server.prompt()
def triage(issue_key: str) -> str:
    """Mẫu câu hỏi phân loại một issue."""
    return f"Đọc {issue_key} rồi đề xuất mức ưu tiên, kèm lý do."


if __name__ == "__main__":
    server.run()
