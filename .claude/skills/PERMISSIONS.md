# Bảng quyền và mức tự do của từng script

| Skill | Script | Quyền dùng | Vì sao cần | Mức tự do | Không được làm |
| --- | --- | --- | --- | --- | --- |
| jmeter-plan-review | `inspect_jmx.py` | Đọc file, chạy python3 | Đọc XML chính xác, không để model tự đếm | Trung bình: script lấy dữ kiện, model viết nhận xét | Sửa .jmx, in ra mật khẩu, gọi mạng |
| test-case-design | `validate_cases.py` | Đọc, ghi file, chạy python3 | Ghi `test-cases.json` và kiểm hình dạng | Cao ở phần thiết kế ca, thấp ở phần kiểm | Tự bỏ qua lỗi, chạy quá 3 lần |
| deploy-qa | `deploy.py` | Chỉ `--dry-run` được duyệt trước | Lần chạy thật phải hiện hộp hỏi quyền | Thấp: đúng một lệnh cố định | Production, tự chạy lại khi lỗi |

`allowed-tools` chỉ duyệt trước, không giới hạn: tool không có trong danh sách vẫn dùng được nếu quyền chung cho phép. Muốn cấm hẳn thì đặt luật `deny` trong `.claude/settings.json` hoặc dùng hook.

`Bash(python3 *)` khá rộng vì cho chạy mọi file Python. Chấp nhận được trên máy cá nhân của bài học. Khi chia sẻ cho team, thu hẹp về đúng đường dẫn script.
