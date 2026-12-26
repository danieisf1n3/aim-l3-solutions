# Mock Project: QA Release Assistant

**Ai dùng.** QA lead chuẩn bị một bản phát hành.

**Giải quyết việc gì.** Trước mỗi bản phát hành, QA lead phải đọc ticket, viết test case, đối chiếu điều kiện phát hành và soạn release notes. Các bước này lặp lại, dễ sót và khó truy căn cứ.

**Cách làm đã chọn.** Một workflow có các bước cố định, vì đường đi đã biết trước. Chỉ bước tìm nguyên nhân CI đỏ mới dùng agent, vì số bước phụ thuộc vào điều nó đọc được.

| Bước | Dùng lại từ | Nhóm kiến thức |
| --- | --- | --- |
| 1. Lấy ticket của bản phát hành | `tools_mcp/server.py` | Tool, MCP |
| 2. Phân loại và sinh test case, có chặn giữa bước | `workflow/ticket_to_tests.py` | Prompt, Workflow |
| 3. Trả lời "đủ điều kiện phát hành chưa" có trích nguồn | `rag/pipeline.py` | RAG |
| 4. CI đỏ thì tìm nguyên nhân | `agent/loop.py` | Agent |
| 5. Soạn release notes | `workflow/release_notes.py` | Workflow |
| 6. QA lead duyệt | Người | Guardrail |

**Giới hạn.** Agent tối đa 25 lượt, 3 lần lặp cùng một lệnh thì dừng. Retry tối đa 3 lần cho lỗi tạm thời. Connector chỉ đọc. Không tự phát hành.

**Đo thành công.** Trên 10 ticket mẫu: số test case QA lead giữ lại không sửa, số phút chuẩn bị so với làm tay, chi phí mỗi bản phát hành.

**Không làm.** Chạy test tự động, sửa code sản phẩm, đẩy lên production.

## Kịch bản demo 10 phút

1. Một ticket rõ ràng đi hết quy trình (3 phút).
2. Ticket có lệnh độc bên trong, cho thấy validator chặn (2 phút).
3. Câu hỏi không có trong tài liệu, hệ thống nói không tìm thấy (1 phút).
4. Trace của lần chạy và chỗ dừng vì lặp (2 phút).
5. Giới hạn và việc sẽ làm tiếp (2 phút).
