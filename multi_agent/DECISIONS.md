# M03: xử lý kết quả mâu thuẫn

Người tích hợp: Võ Huỳnh Yến Nhi.

## Bài tập: hai đề xuất API cho `answer()`

Mở hai phiên riêng, giao cùng một câu hỏi: "Khi RAG không trả lời được thì `answer()` nên báo thế nào?" Phiên A bảo vệ cách trả giá trị, phiên B bảo vệ cách ném exception.

| | Đề xuất A | Đề xuất B |
| --- | --- | --- |
| Cách báo | Trả dict có `ok` và câu không tìm thấy cố định | Ném `NotFoundError` |
| Lợi | Người gọi hiển thị thẳng, không cần try | Không thể vô tình bỏ qua |
| Rủi ro | Người gọi quên kiểm `ok` | Trường hợp bình thường thành lỗi |

## Tiêu chí quyết định, viết trước khi xem kết quả

1. Câu hỏi không có đáp án là chuyện thường, không được làm sập bước đánh giá.
2. Phân biệt được "tài liệu không có" với "model trả sai cả ba lần".

## Test phân xử

`test_rag_abstains_and_flags_bad_output` trong `tests/test_all.py` kiểm cả hai tiêu chí.

## Quyết định

Code hiện tại theo A: `ok=True` khi tài liệu không có, `ok=False` khi output không qua kiểm tra.

| Ngày | Mâu thuẫn | Bằng chứng | Quyết định | Người quyết |
| --- | --- | --- | --- | --- |
| (điền khi làm) | | | | |

## So với một agent

Điền sau khi chạy. Không có số này thì mục 4 của DoD G5 chưa đạt.

| Cách làm | Lỗi thật tìm được | Tổng token | Thời gian | Phút review |
| --- | --- | --- | --- | --- |
| Một phiên làm cả ba việc | | | | |
| Ba phiên song song | | | | |
