"""Cổng gọi model duy nhất cho cả repo. Chạy bằng license cá nhân qua `claude -p`.

Biến môi trường: AIM_MODEL (ghim model), AIM_EFFORT (low|medium|high).
"""
import hashlib
import json
import os
import random
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined

ROOT = Path(__file__).resolve().parent.parent
LOG = ROOT / "results" / "calls.jsonl"
MODEL = os.environ.get("AIM_MODEL", "claude-sonnet-5-6")
EFFORT = os.environ.get("AIM_EFFORT", "low")
MAX_VAR_CHARS = 20_000


class TransientError(Exception):
    """429, 529, 5xx, timeout: được retry có giới hạn."""


class PermanentError(Exception):
    """400, 401, 403, refusal: không retry."""


def render(template: str, **variables):
    """Render nghiêm ngặt: thiếu biến là lỗi, ký tự < & trong biến được escape."""
    for key, value in variables.items():
        if isinstance(value, str) and len(value) > MAX_VAR_CHARS:
            raise ValueError(f"{key} dài quá {MAX_VAR_CHARS} ký tự")
    # Chỉ escape & và <: đủ để biến không đóng được thẻ, mà dấu nháy vẫn khớp nguyên văn khi trích dẫn.
    variables = {k: v.replace("&", "&amp;").replace("<", "&lt;") if isinstance(v, str) else v
                 for k, v in variables.items()}
    path = ROOT / template
    env = Environment(loader=FileSystemLoader(path.parent), undefined=StrictUndefined)
    text = env.get_template(path.name).render(**variables)
    return text, {"template": template, "hash": hashlib.sha256(text.encode()).hexdigest()[:12]}


def _claude_cli(system: str, prompt: str, schema, effort: str) -> dict:
    # --tools "" + --safe-mode: bài prompt không cần tool, skill hay cấu hình cá nhân.
    cmd = ["claude", "-p", "--output-format", "json", "--model", MODEL, "--effort", effort,
           "--tools", "", "--system-prompt", system]
    if schema:
        cmd += ["--json-schema", json.dumps(schema)]
    try:
        run = subprocess.run(cmd, input=prompt, capture_output=True, text=True, timeout=180)
    except subprocess.TimeoutExpired as err:
        raise TransientError("timeout") from err
    try:
        body = json.loads(run.stdout)
    except json.JSONDecodeError as err:
        raise PermanentError(f"CLI không trả JSON: {(run.stderr or run.stdout)[:300]}") from err
    if body.get("is_error"):
        message = str(body.get("result"))
        transient = any(code in message for code in ("429", "529", "500", "502", "503", "timeout"))
        raise (TransientError if transient else PermanentError)(message[:300])
    return body


def ask(system, prompt, schema=None, meta=None, effort=None, backend=_claude_cli, sleep=time.sleep):
    """Trả về (text hoặc dict nếu có schema). Lỗi tạm thời: tối đa 3 lần, backoff + jitter."""
    effort = effort or EFFORT
    for attempt in range(1, 4):
        start = time.time()
        try:
            body = backend(system, prompt, schema, effort)
            break
        except TransientError:
            if attempt == 3:
                raise
            sleep(2 ** attempt + random.random())
    LOG.parent.mkdir(exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                            "model": MODEL, "effort": effort, "attempt": attempt,
                            "latency_s": round(time.time() - start, 2),
                            "usage": body.get("usage"), "cost_usd": body.get("total_cost_usd"),
                            **(meta or {})}, ensure_ascii=False) + "\n")
    if schema:
        if body.get("structured_output") is not None:
            return body["structured_output"]
        try:
            return json.loads(body["result"])
        except (json.JSONDecodeError, TypeError):
            return {"_invalid": str(body.get("result"))[:500]}
    return body["result"]
