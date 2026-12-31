# Mô hình đe doạ của connector issues

| Đe doạ | Chốt chặn | Bằng chứng |
| --- | --- | --- |
| Model bị dụ xoá issue | Server chỉ có scope `read`, host có luật `deny` và không đưa tool này cho model | `results/t02_client_check.txt`, dòng delete_issue |
| Model tự ghi bình luận khi chưa ai đồng ý | Luật `ask`: người dùng duyệt từng lần; server vẫn chặn khi scope là `read` | `results/t01_host.txt`, lượt t5 và t6 |
| Thử lại làm ghi trùng | `add_comment` bắt buộc có `idempotency_key` | `results/t01_host.txt`, lượt t7 |
| Nội dung issue chứa lệnh độc | Kết quả tool là dữ liệu, connector không có đường gửi ra ngoài | Bộ ca ở `p03_injection` |
| Token lọt vào trace | Server không nhận token qua tham số tool, log chỉ ghi tên tool và mã issue | `test_server_denies_writes_and_never_leaks_token` trong `tests/test_g3.py` |
| Confused deputy: server dùng quyền rộng thay người gọi | Bản dùng thật cần OAuth 2.1, token cấp riêng cho server này, không chuyển tiếp token của client | Chưa có trong bản local |

**Vai trò.** Host là ứng dụng chạy model (Claude Code). Client là phần trong host giữ một kết nối. Server là chương trình cung cấp khả năng.

**Primitives.** Tool do model quyết định gọi. Resource là dữ liệu do ứng dụng đưa vào. Prompt là mẫu do người dùng chọn.

**Transport.** stdio khi server chạy cùng máy, một người dùng. Streamable HTTP khi server ở xa hoặc nhiều người dùng chung, và lúc đó cần xác thực.

**Luật allow / ask / deny.**

| Tool | Host | Server ở scope `read` | Vì sao |
| --- | --- | --- | --- |
| `get_issue`, `search_issues` | allow | Chạy | Chỉ đọc |
| `add_comment` | ask | Từ chối | Có ghi, sửa lại được, cần người duyệt |
| `delete_issue` | deny | Từ chối | Không hoàn tác được, việc này không cần tới |

Hai lớp độc lập: host cấu hình sai thì server vẫn chặn.
