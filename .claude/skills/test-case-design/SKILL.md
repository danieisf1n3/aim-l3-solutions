---
name: test-case-design
description: Designs manual test cases from a user story, requirement or acceptance criteria and saves them as validated JSON plus a Markdown table. Use when the user asks to write, generate or design test cases or test scenarios from a requirement. Not for reviewing JMeter plans, writing automation code, or running tests.
license: MIT
metadata:
  owner: yen-nhi
  version: "1.1.0"
allowed-tools: Read Write Edit Bash(python3 "${CLAUDE_SKILL_DIR}/scripts/validate_cases.py" *)
---

# Test case design

## Workflow

1. **Read the requirement.** If the user gave none, ask for it and stop here. Do not invent limits, messages or field names. Put each missing fact in `open_questions`.
2. **List the rules.** Number every testable rule R1, R2 and so on, with the sentence it comes from.
3. **Choose the technique for each rule.**
   - Number or length limit: boundary values, at the limit and one step on each side.
   - Several conditions together: decision table.
   - Status that changes: state transitions, including one transition that is not allowed.
   - Anything else: one valid and one invalid class.
4. **Draft** the cases in `test-cases.json`, shaped like `assets/example.json`.
5. **Validate, fix, validate again.** Run `python3 "${CLAUDE_SKILL_DIR}/scripts/validate_cases.py" test-cases.json`.
   - Exit 0: go to step 6.
   - Exit 1: fix only the lines the script names, then run it again.
   - Stop after 3 runs. If errors remain, show them to the user with the label `NOT VALIDATED` and skip step 6.
6. **Render.** Run the same command with `--markdown` and give the user the table, the open questions and the number of validation runs used.

## Rules

- One expected result per step, because a failed step must point to one cause.
- `requirement` in each case names a rule from step 2. A rule with no case must appear in `open_questions`.
- Write steps a new tester can follow without asking: exact screen, exact data.
