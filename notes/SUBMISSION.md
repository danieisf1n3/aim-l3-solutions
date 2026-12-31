# Submission summary

All checkpoints ran on claude-sonnet-5-6 with effort low.

| Checkpoint | Result |
| --- | --- |
| P01 | 6/6 valid, all first-pass |
| P02 | 25 ca (thêm 5 ca khó): v1 25/25, v2 24/25 (ca 23 sai) |
| P03 | 17 ca (thêm 5 mới): 16/17, A15 bỏ sót cảnh báo |
| S01 | 3/3 skills pass spec + log agent gọi skill (s01_skill_invocation.md) |
| S03 | Baseline 17/21 vs skill 21/21 (chạy từ bản sao không có .claude/skills) + script review |
| S04 | Precision 100%, Recall 100% on 24 prompts |
| S05 | Quyền thu hẹp từ `Bash(python3 *)` về script cụ thể (v1.1.0) |
| S06 | Log feedback loop: validate lỗi → sửa → validate pass (s06_feedback_loop_log.md) |
| S07 | PR sửa quyền skill + changelog + eval trước/sau |
| T01 | Host validates name, schema, policy |
| T02/T03 | MCP client-server: search, 404, deny all work |
| A01/A02/A08 | Agent fixes bug in 5 turns, detects stuck in 3 |
| A06 | 7/7 guard hook tests pass |
| M01–M03 | Three branches: m01-tests, m01-docs, m01-review |
| O01–O03 | Orchestrator: partial with retry, score 1.0 |
| W01/W02 | Ticket→tests with parallel review |
| W03 | Release notes (correctly skips internal commits) |
| H01/H02 | HARNESS.md + stream-json trace |
| R01/R02 | 100% retrieval, 10/10 answers, 2/2 abstain |
| Mock Project | MOCK_PROJECT.md |
