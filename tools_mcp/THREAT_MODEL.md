# Mô hình đe doạ của connector issues

| Đe doạ | Chốt chặn | Bằng chứng |
| --- | --- | --- |
| Model bị dụ xoá issue | Server chỉ có scope `read`, host có luật `deny` | `python -m tools_mcp.client_check`, dòng delete_issue |
| Nội dung issue chứa lệnh độc | Kết quả tool là dữ liệu, connector không có đường gửi ra ngoài | Bộ ca ở `p03_injection` |
| Token lọt vào trace | Server không nhận token qua tham số tool, log chỉ ghi mã issue | Dòng `audit` trên stderr |
| Confused deputy: server dùng quyền rộng thay người gọi | Bản dùng thật cần OAuth 2.1, token cấp riêng cho server này, không chuyển tiếp token của client | Chưa có trong bản local |

**Vai trò.** Host là ứng dụng chạy model (Claude Code). Client là phần trong host giữ một kết nối. Server là chương trình cung cấp khả năng.

**Primitives.** Tool do model quyết định gọi. Resource là dữ liệu do ứng dụng đưa vào. Prompt là mẫu do người dùng chọn.

**Transport.** stdio khi server chạy cùng máy, một người dùng. Streamable HTTP khi server ở xa hoặc nhiều người dùng chung, và lúc đó cần xác thực.
