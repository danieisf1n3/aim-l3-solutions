# H01, H02: harness và cách một skill chạy trong đó

## Phần nào do model, phần nào do harness

| Việc | Ai làm | Trong repo này |
| --- | --- | --- |
| Chọn bước tiếp theo, chọn tool và tham số | Model đề xuất | `content` trả về từ `model()` |
| Kiểm tên tool, tham số, quyền | Harness | `tools_mcp/host.py`, `.claude/settings.json` |
| Chạy tool, trả kết quả thật | Harness | `run_tool` trong `agent/loop.py` |
| Dừng khi quá lượt, token, thời gian, lặp | Harness | `Limits` trong `agent/loop.py` |
| Kiểm đã xong thật chưa | Harness | `gate()` |
| Lưu trạng thái, ghi trace | Harness | `state_path`, `trace_path` |

## Ba mức nạp của skill

1. **Luôn có:** name và description của mọi skill, nạp khi mở phiên.
2. **Khi được chọn:** phần thân SKILL.md.
3. **Khi cần:** file trong `references/`, và output của script. Mã nguồn script không vào ngữ cảnh.

## Lần theo khi skill chạy sai

| Câu hỏi | Xem ở đâu | Nếu không |
| --- | --- | --- |
| Có được tìm thấy không? | Hỏi trong phiên: "Có những skill nào?" | Sai thư mục hoặc frontmatter hỏng, chạy `python -m evals.skill.check_spec` |
| Có được chọn không? | Lượt gọi tool `Skill` trong log stream-json | Sửa description |
| Có được nạp không? | Các bước tiếp theo có bám checklist của SKILL.md không | Phần thân quá dài hoặc mơ hồ |
| Script có chạy không? | Lượt gọi Bash và kết quả | Thiếu quyền hoặc harness không có shell |

Lấy log cho H02:

```bash
claude -p "Review file evals/skill/fixtures/checkout.jmx" --verbose --output-format stream-json \
  --allowedTools "Read" "Skill" "Bash(python3 *inspect_jmx.py *)" > results/h02.jsonl
```

## Tự viết vòng lặp hay dùng harness có sẵn

| Nhu cầu | Vòng lặp tự viết (`agent/loop.py`) | Claude Code hoặc Agent SDK | LangGraph |
| --- | --- | --- | --- |
| Lưu và chạy tiếp | Tự viết, một file JSON | Có sẵn theo phiên | Có sẵn qua checkpointer |
| Duyệt hành động | Tự viết, hàm `approve` | Có sẵn allow, ask, deny và hook | Dừng graph chờ người |
| Trace | Tự viết, JSONL | Có sẵn log phiên | Qua công cụ tích hợp |
| Sandbox | Không có | Có tuỳ chọn | Tự lo |

Lựa chọn: dùng Claude Code cho Mock Project, vì cần skill, quyền và hook ngay từ đầu. Giữ `agent/loop.py` để giải thích được từng phần bên trong.
