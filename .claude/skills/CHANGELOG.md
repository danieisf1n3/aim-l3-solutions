# Changelog

Người phụ trách: yen-nhi. Phiên bản nằm ở `metadata.version` trong từng SKILL.md. Mỗi bản phát hành kèm bảng trong `results/`.

Tăng số cuối khi sửa câu chữ, số giữa khi đổi description hoặc thêm bước, số đầu khi đổi định dạng output.

## jmeter-plan-review

### 1.1.0
- Thu hẹp `allowed-tools` từ `Bash(python3 *)` về `Bash(python3 "${CLAUDE_SKILL_DIR}/scripts/inspect_jmx.py" *)`, chỉ cho chạy đúng script của skill.

### 1.0.0
- Bản đầu, 6 luật kiểm: timeouts, assertions, ramp_up, heavy_listener, hardcoded_secret, think_time.

## test-case-design

### 1.1.0
- Thu hẹp `allowed-tools` từ `Bash(python3 *)` về `Bash(python3 "${CLAUDE_SKILL_DIR}/scripts/validate_cases.py" *)`, chỉ cho chạy đúng script của skill.

### 1.0.0
- Bản đầu, vòng kiểm tra tối đa 3 lần.

## deploy-qa

### 1.1.0
- Thu hẹp `allowed-tools` từ `Bash(python3 *deploy.py * --dry-run)` về `Bash(python3 "${CLAUDE_SKILL_DIR}/scripts/deploy.py" * --dry-run)`, chỉ cho chạy đúng script trong thư mục skill.

### 1.0.0
- Bản đầu, chỉ cho phép qa và staging.

## Ngừng dùng

Bản cũ được giữ 30 ngày sau khi có bản mới, ghi `deprecated` ở changelog, rồi xoá bằng một PR riêng.
