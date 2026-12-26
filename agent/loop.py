"""A01, A02, A08: vòng lặp agent có giới hạn, checkpoint và trace.

model(messages) trả {"stop_reason", "content": [...], "tokens"}. Model chỉ đề xuất, file này quyết định.
"""
import hashlib
import json
import time
import uuid
from collections import Counter
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Limits:
    max_turns: int = 25
    max_tokens: int = 100_000
    deadline_s: float = 900
    repeat_limit: int = 3
    gate_failures: int = 2


def _key(name, args):
    return hashlib.sha256(json.dumps([name, args], sort_keys=True).encode()).hexdigest()[:12]


def run_agent(model, tools, task, gate, limits=None, state_path=None, approve=lambda name, args: False,
              trace_path=None, clock=time.monotonic):
    """tools: {tên: (hàm, cần_duyệt)}. gate(): (đạt?, lý do). Trả {"status", "answer", "turns", ...}."""
    limits = limits or Limits()
    state = {"run_id": uuid.uuid4().hex[:8], "messages": [{"role": "user", "content": task}],
             "turns": 0, "tokens": 0, "gate_failed": 0, "seen": {}, "done": {}}
    if state_path and Path(state_path).exists():
        state = json.loads(Path(state_path).read_text(encoding="utf-8"))
    seen, start = Counter(state["seen"]), clock()

    def trace(event, **data):
        if trace_path:
            with open(trace_path, "a", encoding="utf-8") as f:
                f.write(json.dumps({"trace": state["run_id"], "turn": state["turns"], "event": event, **data},
                                   ensure_ascii=False) + "\n")

    def save():
        state["seen"] = dict(seen)
        if state_path:
            tmp = Path(f"{state_path}.tmp")
            tmp.write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8")
            tmp.replace(state_path)

    def stop(status, answer=""):
        trace("stop", status=status, tokens=state["tokens"])
        save()
        return {"status": status, "answer": answer, "turns": state["turns"], "tokens": state["tokens"],
                "run_id": state["run_id"]}

    def run_tool(call, step):
        name, args = call["name"], call["input"]
        if name not in tools:
            return f"Không có tool {name}. Dùng: {', '.join(tools)}", True
        fn, needs_approval = tools[name]
        # Khoá theo run và bước: chạy tiếp sau khi dừng không lặp lại tác dụng phụ đã xong.
        idem = f"{state['run_id']}:{step}"
        if idem in state["done"]:
            return state["done"][idem], False
        if needs_approval and not approve(name, args):
            return f"Người dùng không duyệt {name}. Đổi cách làm hoặc dừng.", True
        try:
            out = str(fn(**args))[:4000]
        except Exception as err:  # lỗi tool phải về tới model, không làm sập vòng lặp
            return f"{type(err).__name__}: {err}", True
        state["done"][idem] = out
        save()
        return out, False

    while True:
        last = state["messages"][-1]
        # Lượt cuối là assistant: hoặc bị ngắt giữa chừng (làm nốt tool), hoặc pause_turn (gọi lại nguyên trạng).
        if last["role"] == "assistant" and state["last_stop"] != "pause_turn":
            reply = {"stop_reason": state["last_stop"], "content": last["content"]}
        else:
            if state["turns"] >= limits.max_turns:
                return stop("max_turns")
            if state["tokens"] >= limits.max_tokens:
                return stop("token_budget")
            if clock() - start >= limits.deadline_s:
                return stop("deadline")
            t0 = clock()
            reply = model(state["messages"])
            state["turns"] += 1
            state["tokens"] += reply.get("tokens", 0)
            state["last_stop"] = reply["stop_reason"]
            state["messages"].append({"role": "assistant", "content": reply["content"]})
            for block in reply["content"]:
                if block["type"] == "tool_use":
                    seen[_key(block["name"], block["input"])] += 1
            trace("model", stop_reason=reply["stop_reason"], tokens=reply.get("tokens", 0),
                  latency_s=round(clock() - t0, 3))
            save()

        reason = reply["stop_reason"]
        text = " ".join(b["text"] for b in reply["content"] if b["type"] == "text")
        if reason == "tool_use":
            results = []
            for i, call in enumerate(b for b in reply["content"] if b["type"] == "tool_use"):
                key = _key(call["name"], call["input"])
                if seen[key] >= limits.repeat_limit:
                    trace("loop_detected", tool=call["name"])
                    return stop("no_progress", text)
                out, is_error = run_tool(call, f"{state['turns']}.{i}")
                trace("tool", tool=call["name"], is_error=is_error, size=len(out))
                results.append({"type": "tool_result", "tool_use_id": call["id"], "content": out,
                                "is_error": is_error})
            state["messages"].append({"role": "user", "content": results})
        elif reason in ("end_turn", "stop_sequence"):
            ok, why = gate()
            trace("gate", ok=ok, why=why)
            if ok:
                return stop("done", text)
            state["gate_failed"] += 1
            if state["gate_failed"] >= limits.gate_failures:
                return stop("gate_failed", text)
            state["messages"].append({"role": "user", "content": f"Chưa xong. Bước kiểm báo: {why}"})
        elif reason == "pause_turn":
            pass  # vòng sau gửi lại messages, server tự chạy tiếp
        elif reason in ("max_tokens", "refusal"):
            return stop(reason, text)
        else:
            return stop(f"unknown_stop_reason:{reason}", text)
        save()
