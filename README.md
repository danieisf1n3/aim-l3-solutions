# AIM L3+: bài làm

Mỗi checkpoint một thư mục. Phần code quanh model đã có test chạy bằng model giả. Kết quả với model thật nằm trong `results/` sau khi bạn tự chạy.

## Cài đặt

Cần Python 3.10 trở lên và Claude Code đã đăng nhập (`claude` chạy được trong terminal).

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q
```

Chọn model và mức effort bằng `AIM_MODEL`, `AIM_EFFORT`. Mặc định là `claude-sonnet-5-6` và `low`. Các lệnh có dấu ● gọi model thật và tính vào hạn mức của bạn.

## Checkpoint, lệnh chạy và bằng chứng

| Checkpoint | Lệnh | Nộp kèm |
| --- | --- | --- |
| P01 | ● `python -m p01_extract_ac.run` | `p01_extract_ac/`, `results/p01.json` |
| P02 | ● `python -m p02_classify_bugs.compare` | `p02_classify_bugs/`, `results/p02.md` |
| P03 | ● `python -m p03_injection.run` | `p03_injection/`, `results/p03.md` |
| S01 | `python -m evals.skill.check_spec` | `.claude/skills/jmeter-plan-review/`, ảnh chụp skill được gọi |
| S03 | ● `python -m evals.skill.outcome_eval --trials 3` | `results/s03.md`, `results/s03_transcripts.md` |
| S04 | ● `python -m evals.skill.trigger_eval` | `evals/skill/trigger_prompts.json`, `results/s04.md` |
| S05 | – | `.claude/skills/deploy-qa/`, `.claude/skills/PERMISSIONS.md` |
| S06 | ● dùng skill trong `claude` | `.claude/skills/test-case-design/`, log có vòng sửa lỗi |
| S07 | – | Link PR, `.claude/skills/CHANGELOG.md` |
| T01 | `python -m tools_mcp.host` | `tools_mcp/host.py`, `results/t01_host.txt` |
| T02, T03 | `python -m tools_mcp.client_check` | `tools_mcp/server.py`, `tools_mcp/THREAT_MODEL.md`, `results/t02_client_check.txt` |
| DoD G3 mục 4 | ● `python -m tools_mcp.tool_choice_eval` | `tools_mcp/tool_choice_cases.json`, `results/tool_choice.md` |
| DoD G3 mục 7 | `python -m tools_mcp.api_request`, thêm `--live` cần API key | `tools_mcp/api_request.py` |
| A01, A02, A08 | `python -m agent.demo_ci` | `agent/loop.py`, `results/agent_trace.jsonl` |
| A06 | `python -m pytest -q -k guard` | `.claude/hooks/guard.py`, `.claude/settings.json` |
| M01–M03 | – | `multi_agent/` và ba branch |
| O01–O03 | `python -m orchestrator.orch` | `orchestrator/orch.py`, log lệnh |
| W01, W02 | ● `python -m workflow.ticket_to_tests "<ticket>"` | `workflow/ticket_to_tests.py`, log lệnh |
| W03 | ● `python -m workflow.release_notes <từ>..<đến>` | `workflow/release_notes.py`, `workflow/RUNBOOK.md` |
| H01, H02 | ● lệnh trong `notes/HARNESS.md` | `notes/HARNESS.md`, `results/h02.jsonl` |
| R01, R02 | `python -m rag.evaluate`, ● thêm `--answers` | `rag/`, `results/rag.md` |
| Mock Project | – | `notes/MOCK_PROJECT.md` |

## Còn là bản mô phỏng

- Issue, tài liệu RAG và log CI là dữ liệu mẫu tự viết.
- `deploy.py` chỉ ghi một dòng vào `results/`, không chạm tới máy chủ nào.
- `agent.demo_ci` và `orchestrator.orch` mặc định dùng model giả viết sẵn. Agent có `--live`, cần API key.
