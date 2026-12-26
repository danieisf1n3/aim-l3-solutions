#!/usr/bin/env python3
"""Validate test-cases.json. Exit 0: valid, 1: fixable errors, 2: file cannot be read."""
import json
import sys

TYPES = {"boundary", "decision", "state", "positive", "negative"}


def validate(data):
    errors, seen, covered = [], set(), set()
    if not isinstance(data, dict):
        return ["top level: must be an object with rules, cases, open_questions"]
    rules, cases, questions = data.get("rules"), data.get("cases"), data.get("open_questions")
    if not isinstance(rules, dict) or not rules:
        return ["rules: must be a non-empty object such as {\"R1\": \"...\"}"]
    if not isinstance(cases, list) or not cases:
        return ["cases: must be a non-empty list"]
    if not isinstance(questions, list):
        errors.append("open_questions: must be a list, use [] when there are none")
        questions = []
    for i, case in enumerate(cases):
        where = f"cases[{i}]"
        if not isinstance(case, dict):
            errors.append(f"{where}: must be an object")
            continue
        for key in ("id", "requirement", "title", "type", "precondition"):
            if not isinstance(case.get(key), str) or not case[key].strip():
                errors.append(f"{where}.{key}: missing or empty")
        if case.get("id") in seen:
            errors.append(f"{where}.id: duplicate {case['id']}")
        seen.add(case.get("id"))
        if case.get("type") not in TYPES:
            errors.append(f"{where}.type: use one of {', '.join(sorted(TYPES))}")
        if case.get("requirement") not in rules:
            errors.append(f"{where}.requirement: {case.get('requirement')} is not in rules")
        covered.add(case.get("requirement"))
        steps = case.get("steps")
        if not isinstance(steps, list) or not steps:
            errors.append(f"{where}.steps: needs at least one step")
            continue
        for j, step in enumerate(steps):
            for key in ("action", "expected"):
                if not isinstance(step, dict) or not str(step.get(key) or "").strip():
                    errors.append(f"{where}.steps[{j}].{key}: missing or empty")
    for rule in rules:
        if rule not in covered and not any(rule in str(q) for q in questions):
            errors.append(f"rules.{rule}: no case covers it, add a case or name {rule} in open_questions")
    return errors


def to_markdown(data):
    def cell(text):
        return str(text).replace("|", "\\|").replace("\n", " ")
    lines = ["| ID | Rule | Title | Precondition | Steps | Expected |", "| --- | --- | --- | --- | --- | --- |"]
    for c in data["cases"]:
        steps = "<br>".join(f"{n}. {cell(s['action'])}" for n, s in enumerate(c["steps"], 1))
        expected = "<br>".join(f"{n}. {cell(s['expected'])}" for n, s in enumerate(c["steps"], 1))
        lines.append(f"| {cell(c['id'])} | {cell(c['requirement'])} | {cell(c['title'])} "
                     f"| {cell(c['precondition'])} | {steps} | {expected} |")
    return "\n".join(lines)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--markdown"]
    if len(args) != 1:
        print("Usage: validate_cases.py <test-cases.json> [--markdown]", file=sys.stderr)
        sys.exit(2)
    try:
        with open(args[0], encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError) as err:
        print(f"Cannot read {args[0]}: {err}", file=sys.stderr)
        sys.exit(2)
    problems = validate(data)
    if problems:
        print("\n".join(problems))
        sys.exit(1)
    print(to_markdown(data) if "--markdown" in sys.argv else f"VALID: {len(data['cases'])} cases")
