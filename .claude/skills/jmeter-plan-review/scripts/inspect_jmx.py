#!/usr/bin/env python3
"""Read-only .jmx inspector. Prints JSON. Exit 0: read ok, 2: cannot read the file."""
import json
import sys
import xml.etree.ElementTree as ET


def prop(element, name):
    for child in element:
        if child.get("name") == name:
            return (child.text or "").strip()
    return ""


def is_literal(value):
    return bool(value) and "${" not in value


def walk(tree_node):
    """JMeter stores children of an element in the hashTree that follows it."""
    children = list(tree_node)
    for i, node in enumerate(children):
        if node.tag == "hashTree":
            continue
        subtree = children[i + 1] if i + 1 < len(children) and children[i + 1].tag == "hashTree" else None
        yield node, subtree
        if subtree is not None:
            yield from walk(subtree)


def inspect(path):
    root = ET.parse(path).getroot()
    nodes = [n for top in root.findall("hashTree") for n in walk(top) if n[0].get("enabled") != "false"]
    findings, groups, samplers = [], [], []

    def add(rule, severity, element, detail):
        findings.append({"rule": rule, "severity": severity, "element": element, "detail": detail})

    has_defaults_timeout = any(
        n.tag == "ConfigTestElement" and prop(n, "HTTPSampler.response_timeout") for n, _ in nodes)
    has_assertion = any("Assertion" in n.tag for n, _ in nodes)
    has_timer = any("Timer" in n.tag for n, _ in nodes)

    for node, _ in nodes:
        name = node.get("testname") or node.tag
        if node.tag == "ThreadGroup":
            users, ramp = prop(node, "ThreadGroup.num_threads"), prop(node, "ThreadGroup.ramp_time")
            groups.append({"name": name, "users": users, "ramp_up_s": ramp})
            if users.isdigit() and ramp.isdigit() and int(users) / max(int(ramp), 1) > 10:
                add("ramp_up", "medium", name, f"{users} users in {ramp} s")
        elif node.tag == "HTTPSamplerProxy":
            samplers.append(name)
            if not prop(node, "HTTPSampler.response_timeout") and not has_defaults_timeout:
                add("timeouts", "high", name, "no response timeout")
            for arg in node.iter("elementProp"):
                key = prop(arg, "Argument.name").lower()
                if any(w in key for w in ("password", "secret", "token", "api_key")) \
                        and is_literal(prop(arg, "Argument.value")):
                    add("hardcoded_secret", "high", name, f"literal value in parameter '{key}'")
        elif node.tag == "ResultCollector" and node.get("guiclass") in ("ViewResultsFullVisualizer", "TableVisualizer"):
            add("heavy_listener", "medium", name, "keeps responses in memory")

    if samplers and not has_assertion:
        add("assertions", "high", "(plan)", "no assertion in the plan")
    if samplers and not has_timer:
        add("think_time", "low", "(plan)", "no timer in the plan")
    return {"thread_groups": groups, "samplers": samplers, "findings": findings}


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: inspect_jmx.py <plan.jmx>", file=sys.stderr)
        sys.exit(2)
    try:
        print(json.dumps(inspect(sys.argv[1]), indent=2))
    except (OSError, ET.ParseError) as err:
        print(f"Cannot read {sys.argv[1]}: {err}. Check the path and that the file is a JMeter plan.", file=sys.stderr)
        sys.exit(2)
