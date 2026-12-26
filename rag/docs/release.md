# Quy trình phát hành (dữ liệu mẫu)

## Lịch phát hành
Phát hành production vào sáng thứ Ba và thứ Năm. Không phát hành chiều thứ Sáu.

## Điều kiện phát hành
Bộ regression đạt 100%, không còn bug mức high, và QA lead xác nhận trên ticket phát hành.

## Rollback
Người trực chạy lại bản tag trước đó trong vòng 15 phút, sau đó mở ticket sự cố và báo kênh release.
