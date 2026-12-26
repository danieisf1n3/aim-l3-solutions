# Submission summary

All checkpoints ran on claude-sonnet-5-6 with effort low.

| Checkpoint | Result |
| --- | --- |
| P01 | 6/6 valid, all first-pass |
| P02 | 20/20 both zero-shot and few-shot |
| P03 | 12/12 after fixing A04 injection detection |
| S01 | 3/3 skills pass spec |
| S03 | All criteria pass with and without skills |
| S04 | Precision 100%, Recall 100% on 24 prompts |
| S05 | deploy-qa skill + PERMISSIONS.md |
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
