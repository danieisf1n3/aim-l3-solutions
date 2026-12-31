# S03: Review ghi chú cho script và thư viện đi kèm

Reviewer: yen-nhi. Ngày: 2026-12-31.

## 1. inspect_jmx.py (jmeter-plan-review)

**Mục đích:** Đọc file .jmx (XML), trích xuất thông tin thread group, sampler, và tìm các vấn đề theo 6 luật: timeouts, assertions, ramp_up, heavy_listener, hardcoded_secret, think_time.

**Thư viện dùng:** `xml.etree.ElementTree` (stdlib), `json` (stdlib), `sys` (stdlib). Không dùng thư viện ngoài.

**Kiểm tra:**
- [x] Chỉ đọc file, không ghi hay sửa .jmx
- [x] Không in ra giá trị mật khẩu, chỉ nêu tên tham số (`literal value in parameter 'password'`)
- [x] Không gọi mạng, không import socket/urllib/requests
- [x] Exit code rõ ràng: 0 = thành công, 2 = không đọc được file
- [x] Xử lý lỗi: bắt OSError và ParseError, in thông báo rồi exit 2
- [x] Hàm `is_literal()` kiểm tra giá trị có phải chuỗi cứng (không chứa `${...}`)

**Rủi ro còn lại:** Không có. Script chỉ đọc và phân tích, không có side effect.

## 2. validate_cases.py (test-case-design)

**Mục đích:** Kiểm tra cấu trúc file `test-cases.json` theo schema cố định, và render markdown table.

**Thư viện dùng:** `json` (stdlib), `sys` (stdlib). Không dùng thư viện ngoài.

**Kiểm tra:**
- [x] Chỉ đọc file JSON đầu vào, không ghi file (ghi file là việc của skill, dùng tool Write)
- [x] Kiểm tra đầy đủ: top-level shape, required fields, type enum, duplicate id, rule coverage
- [x] Exit code rõ ràng: 0 = hợp lệ, 1 = có lỗi sửa được, 2 = không đọc được file
- [x] Không gọi mạng

**Rủi ro còn lại:** Không có. Script thuần validation.

## 3. deploy.py (deploy-qa)

**Mục đích:** Deploy (training version) ghi record vào file local, không gọi server thật.

**Thư viện dùng:** `argparse`, `json`, `re`, `sys`, `pathlib` (tất cả stdlib). Không dùng thư viện ngoài.

**Kiểm tra:**
- [x] Chỉ cho phép environment `qa` và `staging`, từ chối production (exit 3)
- [x] Version phải đúng format `v1.2.3` (regex fullmatch)
- [x] Có `--dry-run` chạy trước, không ghi gì
- [x] Chạy thật chỉ ghi thêm 1 dòng vào `results/deployments.jsonl`
- [x] Không gọi mạng, không chạy subprocess

**Rủi ro còn lại:** Không có. Script chỉ ghi file local trong repo.

## Kết luận

Cả 3 script đều:
- Chỉ dùng thư viện chuẩn Python, không cần `pip install` thêm
- Không gọi mạng, không chạy subprocess
- Có exit code rõ ràng để skill biết dừng hay tiếp
- Không có side effect ngoài mục đích (inspect chỉ đọc, validate chỉ đọc, deploy chỉ ghi 1 file local)
