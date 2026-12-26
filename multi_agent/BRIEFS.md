# M01, M02: ba phiên song song và bản giao việc

## Tạo worktree

```bash
git worktree add ../aim-tests  -b m01-tests
git worktree add ../aim-docs   -b m01-docs
git worktree add ../aim-review -b m01-review
```

Mở `claude` trong từng thư mục, dán bản giao việc tương ứng. Gộp lần lượt tests, docs, review rồi chạy `python -m pytest -q`.

## Phân chia file

| Phiên | Được sửa | Không được sửa |
| --- | --- | --- |
| Tests | `tests/test_rag_extra.py` (file mới) | Mọi file khác |
| Docs | `rag/README.md` (file mới) | Mọi file khác |
| Review | `multi_agent/review_rag.md` (file mới) | Mọi file khác |

## Bản giao việc: Tests

- **Mục tiêu:** tìm lỗi của `rag/pipeline.py` bằng test mới.
- **Trong phạm vi:** `load_chunks`, `Index.search`, `answer` với model giả.
- **Ngoài phạm vi:** sửa code, gọi model thật.
- **Input:** `rag/pipeline.py`, `tests/test_all.py`.
- **Tool:** Read, Grep, Write, `python -m pytest`.
- **Output:** file test, kèm tối đa 10 dòng: hành vi đã phủ, lỗi tìm thấy với `file:dòng`, lệnh đã chạy và kết quả.
- **Ngân sách:** 20 lượt hoặc 15 phút.
- **Dừng khi:** có 5 test đạt, hoặc có một test cho thấy lỗi thật. Hết ngân sách thì trả phần đã có và ghi rõ là chưa xong.

## Bản giao việc: Docs

- **Mục tiêu:** một người mới chạy được RAG trong 5 phút.
- **Trong phạm vi:** cài đặt, hai lệnh chạy, cách thêm tài liệu.
- **Ngoài phạm vi:** lý thuyết RAG, sửa code.
- **Input:** `rag/`, `README.md`.
- **Tool:** Read, Write, `python -m rag.evaluate`.
- **Output:** `rag/README.md` dưới 60 dòng, kèm output thật của lệnh đã chạy.
- **Ngân sách:** 12 lượt hoặc 10 phút.
- **Dừng khi:** mọi lệnh trong file đã chạy thử.

## Bản giao việc: Review

- **Mục tiêu:** tìm rủi ro trong giao diện của `rag/pipeline.py` trước khi dùng cho Mock Project.
- **Trong phạm vi:** tên hàm, giá trị trả về, cách báo lỗi, prompt injection từ tài liệu.
- **Ngoài phạm vi:** sửa code.
- **Input:** `rag/`, `common/checked.py`.
- **Tool:** Read, Grep, Write.
- **Output:** tối đa 5 phát hiện, mỗi phát hiện có `file:dòng`, tình huống hỏng cụ thể và mức độ.
- **Ngân sách:** 15 lượt hoặc 10 phút.
- **Dừng khi:** đã đọc hết hai input.
