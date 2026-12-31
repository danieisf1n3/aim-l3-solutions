# S01: Bằng chứng agent gọi đúng skill

Trích từ stream-json log của phiên Claude Code chạy ngày 2026-12-31.

## Agent nhận prompt → gọi Skill tool

Prompt người dùng: "Thiết kế test case cho yêu cầu sau (nhiều điều kiện phức tạp): R1: Giỏ hàng tối đa 20 sản phẩm..."

Agent gọi:
```json
{
  "type": "tool_use",
  "id": "toolu_019ijorovBfsJMKQkHhvWZ9n",
  "name": "Skill",
  "input": {
    "skill": "test-case-design",
    "args": "R1: Giỏ hàng tối đa 20 sản phẩm, mỗi sản phẩm tối đa 99 cái.\nR2: Mã giảm giá chỉ dùng được 1 lần..."
  },
  "caller": {
    "type": "direct"
  }
}
```

## Skill được kích hoạt đúng

```json
{
  "tool_use_result": {
    "success": true,
    "commandName": "test-case-design",
    "allowedTools": [
      "Read",
      "Write",
      "Edit",
      "Bash(python3 \"${CLAUDE_SKILL_DIR}/scripts/validate_cases.py\" *)"
    ]
  }
}
```

## Các bước skill thực hiện

1. `Read` → đọc `assets/example.json` để biết cấu trúc
2. `Read` → đọc `scripts/validate_cases.py` để biết quy tắc
3. `Glob` → tìm file test-cases.json hiện có
4. `Write` → tạo `test-cases.json` với 30 cases
5. `Bash` → chạy `validate_cases.py test-cases.json` → VALID: 30 cases
6. `Bash` → chạy `validate_cases.py test-cases.json --markdown` → render bảng

Agent gọi đúng skill `test-case-design` khi nhận prompt thiết kế test case. Skill chạy đủ workflow 6 bước.
