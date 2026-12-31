# S06: Log chạy skill test-case-design có vòng sửa lỗi

## Phần 1: Chạy skill thật qua Claude Code

**Prompt:** "Thiết kế test case cho yêu cầu: giỏ hàng tối đa 20 sản phẩm, mỗi SP tối đa 99 cái; mã giảm giá dùng 1 lần, giảm tối đa 50%, đơn tối thiểu 200k; trạng thái đơn chuyển theo thứ tự; COD chỉ cho đơn dưới 5 triệu."

**Model:** claude-sonnet-5-6

### Bước 1: Agent gọi đúng skill
```
[TOOL_USE] Skill: {"skill": "test-case-design", "args": "R1: Giỏ hàng tối đa 20 sản phẩm..."}
```

### Bước 2: Skill đọc example và viết test-cases.json
```
[TOOL_USE] Read: assets/example.json
[TOOL_USE] Write: test-cases.json (30 cases, 4 rules)
```

### Bước 3: Validate lần 1
```
[TOOL_USE] Bash: python3 .claude/skills/test-case-design/scripts/validate_cases.py test-cases.json
```
Kết quả: `VALID: 30 cases` (exit 0). Agent tạo đúng ngay lần đầu.

### Bước 4: Render markdown
Agent gọi validate với `--markdown` và trả bảng cho người dùng.

---

## Phần 2: Minh hoạ vòng sửa lỗi (validation error → fix → pass)

Để chứng minh cơ chế feedback loop hoạt động, dưới đây là một lần chạy khi JSON ban đầu có lỗi.

### Lần validate 1: có lỗi (exit 1)

File `test-cases.json` ban đầu có 5 lỗi:

```
$ python3 scripts/validate_cases.py test-cases.json

open_questions: must be a list, use [] when there are none
cases[1].id: duplicate TC-001
cases[1].type: use one of boundary, decision, negative, positive, state
cases[1].requirement: R3 is not in rules
rules.R2: no case covers it, add a case or name R2 in open_questions
```

Exit code: 1

### Phần sửa

Theo workflow bước 5: "fix only the lines the script names, then run it again."

| Lỗi | Sửa |
| --- | --- |
| `open_questions: must be a list` | Thêm `"open_questions": []` |
| `cases[1].id: duplicate TC-001` | Đổi thành `TC-002` |
| `cases[1].type: use one of ...` | Đổi `invalid_type` → `negative` |
| `cases[1].requirement: R3 is not in rules` | Đổi `R3` → `R1` |
| `rules.R2: no case covers it` | Thêm TC-003 cho R2 |

### Lần validate 2: sau khi sửa (exit 0)

```
$ python3 scripts/validate_cases.py test-cases.json

VALID: 3 cases
```

Exit code: 0 → chuyển sang bước 6 (render markdown).

---

## Kết luận

- Workflow có vòng lặp rõ ràng: validate → nếu lỗi thì sửa → validate lại.
- Giới hạn 3 lần chạy validate, sau đó dừng và báo `NOT VALIDATED`.
- Script `validate_cases.py` chỉ ra chính xác dòng lỗi, giúp agent sửa đúng chỗ.
