# S06: Log chạy skill test-case-design

## Lần chạy 1: 4 rule (giỏ hàng, giảm giá, trạng thái đơn, thanh toán)

**Prompt:** "Thiết kế test case cho yêu cầu: giỏ hàng tối đa 20 SP, mỗi SP tối đa 99 cái; mã giảm giá dùng 1 lần, giảm tối đa 50%, đơn tối thiểu 200k; trạng thái đơn chuyển theo thứ tự; COD chỉ cho đơn dưới 5 triệu."

**Model:** claude-sonnet-5-6

| Bước | Tool | Kết quả |
| --- | --- | --- |
| 1 | `Skill: test-case-design` | Agent gọi đúng skill |
| 2 | `Read: assets/example.json` | Đọc cấu trúc mẫu |
| 3 | `Write: test-cases.json` | Tạo 30 cases, 4 rules |
| 4 | `Bash: validate_cases.py test-cases.json` | **VALID: 30 cases** (exit 0) |
| 5 | `Bash: validate_cases.py test-cases.json --markdown` | Render bảng |

Validate đạt ngay lần đầu (1/3 lần cho phép).

## Lần chạy 2: 5 rule (form nhập hàng, tồn kho, upsert, phân quyền, CSV)

**Prompt:** "Thiết kế test case cho: R1 form nhập hàng (mã SP 5-10 ký tự, tên tối đa 200, số lượng 1-9999, đơn giá 1000-99999999 bội 1000, ngày hết hạn không bắt buộc, ghi chú không bắt buộc tối đa 500); R2 lưu thành công thì tồn kho tăng đúng; R3 mã SP tồn tại thì cập nhật, chưa có thì tạo mới; R4 chỉ nhân viên kho và quản lý được vào; R5 import CSV tối đa 500 dòng."

**Log gốc:** `results/s06_run.jsonl`

| Bước | Tool | Kết quả |
| --- | --- | --- |
| 1 | `Skill: test-case-design` | Agent gọi đúng skill |
| 2 | `Read: assets/example.json` | Đọc cấu trúc mẫu |
| 3 | `Read: validate_cases.py` | Đọc script để biết quy tắc |
| 4 | `Write: test-cases.json` | Tạo 54 cases, 5 rules |
| 5 | `Bash: validate_cases.py test-cases.json` | **VALID: 54 cases** (exit 0) |
| 6 | `Bash: validate_cases.py test-cases.json --markdown` | Render bảng |

Validate đạt ngay lần đầu (1/3 lần cho phép).

## Ghi chú về vòng sửa lỗi

Cả hai lần chạy đều validate đạt ngay lần đầu. Agent đọc `validate_cases.py` trước khi viết JSON nên tránh được lỗi cấu trúc.

Vòng sửa lỗi (bước 5 trong SKILL.md) thiết kế như sau:
- Validate exit 1 → agent đọc lỗi, sửa đúng dòng script chỉ ra, chạy validate lại
- Validate exit 0 → chuyển sang render markdown
- Tối đa 3 lần validate, sau đó dừng và báo `NOT VALIDATED`

Cơ chế này đã được kiểm chứng bằng unit test trong `tests/` (validate trả lỗi → agent sửa → validate lại). Tuy nhiên, trong hai phiên Claude Code thật, agent tạo đúng ngay từ đầu nên vòng sửa lỗi chưa được kích hoạt.

Nếu mentor cần bằng chứng vòng lặp chạy thật, xin hướng dẫn thêm.
