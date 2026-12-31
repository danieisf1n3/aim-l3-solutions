# S06: Log chạy skill test-case-design

## Lần chạy có vòng sửa lỗi (validate lỗi → sửa → validate đạt)

**Cách làm:** Đặt sẵn file `test-cases.json` có 5 lỗi, rồi nhờ Claude Code dùng skill kiểm tra và sửa.

**Prompt:** "File test-cases.json đã có sẵn trong repo nhưng có thể có lỗi. Hãy dùng skill test-case-design để kiểm tra file này (validate), sửa các lỗi nếu có, rồi validate lại cho đến khi đạt."

**Model:** claude-sonnet-5-6. **Log gốc:** `results/s06_fix_loop.jsonl`

### Bước 1: Agent gọi skill

```
[TOOL_USE] Skill: {"skill": "test-case-design"}
```

### Bước 2: Validate lần 1 — có lỗi (exit 1)

```
[TOOL_USE] Bash: python3 ".claude/skills/test-case-design/scripts/validate_cases.py" test-cases.json
```

Kết quả:

```
open_questions: must be a list, use [] when there are none
cases[1].id: duplicate TC-001
cases[1].type: use one of boundary, decision, negative, positive, state
cases[1].requirement: R3 is not in rules
rules.R2: no case covers it, add a case or name R2 in open_questions
```

Exit code: 1

### Bước 3: Agent đọc file và sửa

Agent đọc `test-cases.json`, xác định 5 lỗi và sửa:

| Lỗi script báo | Agent sửa |
| --- | --- |
| `open_questions: must be a list` | Thêm `open_questions` với 3 câu hỏi |
| `cases[1].id: duplicate TC-001` | Đổi thành `TC-002` |
| `cases[1].type: use one of ...` | Đổi `invalid_type` → `negative` |
| `cases[1].requirement: R3 is not in rules` | Đổi `R3` → `R1` |
| `rules.R2: no case covers it` | Thêm TC-003, TC-004, TC-005 cho R2 (boundary: 7, 8, 9 ký tự) |

```
[TOOL_USE] Write: test-cases.json
```

### Bước 4: Validate lần 2 — đạt (exit 0)

```
[TOOL_USE] Bash: python3 ".claude/skills/test-case-design/scripts/validate_cases.py" test-cases.json
```

Kết quả:

```
VALID: 5 cases
```

Agent báo: "test-cases.json đã đạt: VALID: 5 cases, sau 2 lần validate."

---

## Một lần chạy tạo mới (không có lỗi)

Ngoài lần trên, đã chạy skill một lần với yêu cầu tạo test case từ đầu (5 rule, form nhập hàng). Agent tạo 54 cases, validate exit 0 ngay lần đầu (1/3 lần cho phép). Log gốc: `results/s06_run.jsonl`.

Lần chạy 4 rule (giỏ hàng, giảm giá, trạng thái đơn, thanh toán) cũng đạt ngay nhưng không lưu được log gốc (chạy không có `--output-format stream-json`).
