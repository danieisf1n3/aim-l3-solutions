# Runbook: trợ lý release notes

| Mục | Nội dung |
| --- | --- |
| Người phụ trách | Võ Huỳnh Yến Nhi |
| Model | Ghim bằng `AIM_MODEL`. Đổi model phải chạy lại đánh giá |
| Theo dõi | `results/calls.jsonl`: latency_s, usage, cost_usd, hash của lượt gọi |
| Ngưỡng cần xem lại | Quá 10% lần chạy có trạng thái `fallback`, hoặc latency_s trên 60 |
| Tắt khẩn cấp | `AIM_RELEASE_NOTES_OFF=1`, công cụ in danh sách commit nguyên bản |
| Rollback | `git revert` PR đổi prompt hoặc model, chạy `python -m pytest -q`, merge lại |
| Góp ý người dùng | Issue có nhãn `release-notes`. Mỗi góp ý đúng thành một ca trong bộ test |
| Bí mật | Dùng phiên đăng nhập của Claude Code hoặc biến môi trường, không ghi vào repo |
