"""Dữ liệu issue mẫu và phần nghiệp vụ, dùng chung cho T01, T02, T03."""
ISSUES = {
    "SHOP-101": {"title": "Áp mã giảm giá hai lần", "status": "In Progress", "assignee": "Lan"},
    "SHOP-102": {"title": "Trang báo cáo tải 45 giây", "status": "Open", "assignee": None},
    "SHOP-103": {"title": "Email đặt lại mật khẩu không gửi", "status": "Done", "assignee": "Minh"},
}


def get_issue(issue_key):
    if issue_key not in ISSUES:
        raise LookupError(f"Không có issue {issue_key}. Dùng search_issues để tìm mã đúng.")
    return {"key": issue_key, **ISSUES[issue_key]}


def search_issues(query, limit=5):
    words = query.lower().split()
    hits = [{"key": k, "title": v["title"], "status": v["status"]} for k, v in ISSUES.items()
            if all(w in f"{k} {v['title']} {v['status']}".lower() for w in words)]
    return {"items": hits[:limit], "total": len(hits), "truncated": len(hits) > limit}


COMMENTS = {}  # {idempotency_key: bình luận đã ghi}


def add_comment(issue_key, body, idempotency_key):
    """Gọi lại với cùng idempotency_key trả kết quả cũ, không ghi lần hai."""
    get_issue(issue_key)
    wanted = {"key": issue_key, "body": body}
    saved = COMMENTS.setdefault(idempotency_key, wanted)
    if saved != wanted:
        raise LookupError(f"idempotency_key {idempotency_key} đã dùng cho nội dung khác. Tạo key mới.")
    return {**saved, "comment_id": f"c-{idempotency_key}"}
