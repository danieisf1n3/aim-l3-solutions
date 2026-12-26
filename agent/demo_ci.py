"""Case A01: gỡ lỗi CI. Model ở đây là kịch bản viết sẵn để thử vòng lặp mà không tốn token.

Chạy: python -m agent.demo_ci
Dùng model thật: python -m agent.demo_ci --live (cần ANTHROPIC_API_KEY và pip install anthropic)
"""
import argparse
import tempfile
from pathlib import Path

from agent.loop import Limits, run_agent
from common.llm import ROOT

BUGGY = "def total(price, percent):\n    return price - percent\n"
FIXED = "def total(price, percent):\n    return price * (100 - percent) / 100\n"


class Workspace:
    def __init__(self, folder):
        self.file = Path(folder) / "discount.py"
        self.file.write_text(BUGGY)

    def read_log(self):
        """Đọc log CI của lần chạy lỗi gần nhất."""
        return "FAILED test_discount.py::test_ten_percent - assert 490000 == 450000 (discount.py:2)"

    def read_file(self):
        """Đọc file discount.py."""
        return self.file.read_text()

    def write_file(self, content):
        """Ghi đè toàn bộ file discount.py bằng content."""
        self.file.write_text(content)
        return "Đã ghi discount.py"

    def run_tests(self):
        """Chạy test của discount.py."""
        ok, why = self.gate()
        return "1 passed" if ok else why

    def gate(self):
        scope = {"__builtins__": {}}  # bài demo; code lạ cần sandbox thật
        try:
            exec(self.file.read_text(), scope)
            value = scope["total"](500_000, 10)
        except Exception as err:
            return False, f"{type(err).__name__}: {err}"
        return value == 450_000, f"total(500000, 10) = {value}, cần 450000"

    def tools(self):
        return {"read_log": (self.read_log, False), "read_file": (self.read_file, False),
                "write_file": (self.write_file, True), "run_tests": (self.run_tests, False)}


def tool(name, n, **args):
    return {"stop_reason": "tool_use", "tokens": 100,
            "content": [{"type": "tool_use", "id": f"t{n}", "name": name, "input": args}]}


def say(text, reason="end_turn"):
    return {"stop_reason": reason, "tokens": 50, "content": [{"type": "text", "text": text}]}


def scripted(replies):
    """Model giả: trả lần lượt theo số lượt assistant đã có, nên chạy tiếp từ checkpoint vẫn đúng chỗ."""
    def model(messages):
        n = sum(m["role"] == "assistant" for m in messages)
        return replies[min(n, len(replies) - 1)]
    return model


GOOD_RUN = [tool("read_log", 1), tool("read_file", 2), tool("write_file", 3, content=FIXED),
            tool("run_tests", 4), say("Phép giảm giá trừ thẳng số phần trăm. Đã sửa discount.py:2, test đạt.")]
STUCK_RUN = [tool("read_log", 1)]


def live_model():
    import anthropic

    from common.llm import MODEL
    client = anthropic.Anthropic()
    empty = {"type": "object", "properties": {}, "additionalProperties": False}
    content = {"type": "object", "properties": {"content": {"type": "string"}}, "required": ["content"],
               "additionalProperties": False}
    specs = [{"name": n, "description": getattr(Workspace, n).__doc__,
              "input_schema": content if n == "write_file" else empty}
             for n in ("read_log", "read_file", "write_file", "run_tests")]

    def model(messages):
        r = client.messages.create(model=MODEL, max_tokens=4000, tools=specs, messages=messages,
                                   system="Tìm nguyên nhân lỗi CI, sửa tối thiểu, chạy test rồi báo kết quả.")
        return {"stop_reason": r.stop_reason, "tokens": r.usage.input_tokens + r.usage.output_tokens,
                "content": [b.model_dump(exclude_none=True) for b in r.content]}
    return model


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    live = parser.parse_args().live
    trace = ROOT / "results" / "agent_trace.jsonl"
    trace.parent.mkdir(exist_ok=True)
    runs = {"sửa được lỗi": GOOD_RUN} | ({} if live else {"kẹt vòng lặp": STUCK_RUN})
    for name, replies in runs.items():
        with tempfile.TemporaryDirectory() as folder:
            ws = Workspace(folder)
            res = run_agent(live_model() if live else scripted(replies), ws.tools(), "CI đang đỏ, tìm và sửa lỗi.",
                            ws.gate, Limits(max_turns=10), trace_path=trace,
                            approve=(lambda n, a: input(f"Cho chạy {n}? (y/n) ") == "y") if live
                            else (lambda n, a: True))
            print(f"{name}: {res}")
    print(f"Trace: {trace}")


if __name__ == "__main__":
    main()
