---
name: jmeter-plan-review
description: Reviews Apache JMeter test plans (.jmx files) and reports load-model, assertion, timeout, listener and credential problems with evidence. Use when the user asks to review, check, audit or debug a .jmx file, thread group, ramp-up, sampler or JMeter script. Not for explaining load testing concepts, writing a new plan from scratch, or reading .jtl result files.
license: MIT
metadata:
  owner: yen-nhi
  version: "1.1.0"
allowed-tools: Read Bash(python3 "${CLAUDE_SKILL_DIR}/scripts/inspect_jmx.py" *)
---

# JMeter plan review

Copy this checklist into your reply and tick each step as you finish it.

- [ ] 1. Locate the plan. If the user gave no path, search for `*.jmx`. If there are none or several, ask which one. Do not review a plan you have not opened.
- [ ] 2. Run `python3 "${CLAUDE_SKILL_DIR}/scripts/inspect_jmx.py" <plan.jmx>`. It prints JSON with facts and findings.
- [ ] 3. If the script exits with code 2, report its error and stop. The file is missing or is not valid XML.
- [ ] 4. For each finding, open `references/checklist.md` and read only the section named by the finding's `rule`.
- [ ] 5. Ask for the target load (users, throughput, duration) if the user has not stated it. Without it, describe the load model but do not judge whether it is enough.
- [ ] 6. Write the report in the format below.

## Report format

Start with one line: `Verdict: ready | fix first`. Use `fix first` when any finding has severity `high`.

Then a table with the columns Severity, Element, Problem, Fix. Every row names the element exactly as it appears in the plan. Finish with the questions still open.

## Example

Script output `{"rule": "timeouts", "severity": "high", "element": "POST /login"}` becomes:

| Severity | Element | Problem | Fix |
| --- | --- | --- | --- |
| high | POST /login | No connect or response timeout, so a hung server blocks the thread | Set connect 5000 ms, response 30000 ms |

## Limits

- Never change the .jmx file unless the user asks.
- Never print a credential value found in the plan. Name the element only.
- Run the script at most twice on the same file. If it still fails, report the error.
