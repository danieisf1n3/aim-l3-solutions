"""O01, O02, O03: chia việc cho worker, retry có ngân sách, tổng hợp và chấm lại.

Chạy bản mô phỏng có một worker lỗi: python -m orchestrator.orch
"""
import random
import threading
import time
from concurrent.futures import ThreadPoolExecutor, wait

from common.llm import PermanentError, TransientError

MAX_WORKERS = 4
MAX_ROUNDS = 3


class BudgetExceeded(Exception):
    pass


class Budget:
    """Một ngân sách chung cho cả run: số lượt gọi và thời gian."""

    def __init__(self, max_calls=20, deadline_s=120):
        self.max_calls, self.calls, self.lock = max_calls, 0, threading.Lock()
        self.end = time.monotonic() + deadline_s

    def take(self):
        with self.lock:
            if self.calls >= self.max_calls or time.monotonic() >= self.end:
                raise BudgetExceeded(f"hết ngân sách sau {self.calls} lượt gọi")
            self.calls += 1


def with_retry(fn, budget, attempts=3, sleep=time.sleep):
    """Chỉ retry lỗi tạm thời. Đây là nơi duy nhất retry trên đường gọi worker."""
    for n in range(1, attempts + 1):
        budget.take()
        try:
            return fn()
        except TransientError:
            if n == attempts:
                raise
            sleep(min(2 ** n, 10) * random.uniform(0.5, 1))


def route(ticket):
    """Thử routing trước: một hệ thống rõ ràng thì không cần orchestrator."""
    areas = {"payment": ("thanh toán", "hoàn tiền"), "auth": ("đăng nhập", "mật khẩu"),
             "search": ("tìm kiếm", "bộ lọc")}
    return [a for a, words in areas.items() if any(w in ticket.lower() for w in words)] or ["triage"]


def orchestrate(ticket, worker, synthesise, evaluate, budget=None, worker_timeout_s=30, sleep=time.sleep):
    """worker(area, ticket) -> {"finding", "evidence"}; evaluate(draft) -> (điểm 0..1, góp ý)."""
    budget = budget or Budget()
    areas = route(ticket)[:MAX_WORKERS]
    found, failed = {}, {}
    pool = ThreadPoolExecutor(max_workers=MAX_WORKERS)
    jobs = {pool.submit(with_retry, lambda a=a: worker(a, ticket), budget, 3, sleep): a for a in areas}
    done, late = wait(jobs, timeout=worker_timeout_s)
    pool.shutdown(wait=False, cancel_futures=True)
    for job in late:
        failed[jobs[job]] = "quá thời gian"
    for job in done:
        try:
            out = job.result()
            if not out.get("evidence"):
                failed[jobs[job]] = "không có bằng chứng"
            else:
                found[jobs[job]] = out
        except (TransientError, PermanentError, BudgetExceeded) as err:
            failed[jobs[job]] = str(err)
    if not found:
        return {"status": "failed", "draft": None, "failed": failed, "calls": budget.calls}

    best, best_score, feedback, status = None, -1.0, None, "needs_review"
    for _ in range(MAX_ROUNDS):
        try:
            budget.take()
            draft = synthesise(found, failed, feedback)
            budget.take()
            score, feedback = evaluate(draft)
        except (BudgetExceeded, TransientError, PermanentError) as err:
            status = f"dừng sớm: {err}"
            break
        improved = score > best_score
        if improved:
            best, best_score = draft, score
        if score >= 0.8:
            status = "partial" if failed else "complete"
            break
        if not improved:
            break
    return {"status": status, "draft": best, "score": best_score, "failed": failed, "calls": budget.calls}


def simulate(sleep=time.sleep):
    def worker(area, ticket):
        if area == "auth":
            raise TransientError("529 overloaded")
        return {"finding": "Cổng thanh toán trả timeout từ 09:12", "evidence": "payment.log:88"}

    def synthesise(found, failed, feedback):
        lines = [f"- {a}: {r['finding']} [{r['evidence']}]" for a, r in found.items()]
        if feedback:
            lines += [f"- {a}: CHƯA KIỂM TRA ĐƯỢC ({why})" for a, why in failed.items()]
        return "\n".join(lines)

    def evaluate(draft):
        named = "CHƯA KIỂM TRA ĐƯỢC" in draft
        return (1.0, None) if named else (0.5, "Nêu tên hệ thống chưa kiểm tra được")

    return orchestrate("Khách không đăng nhập được và thanh toán bị treo", worker, synthesise, evaluate, sleep=sleep)


if __name__ == "__main__":
    for key, value in simulate().items():
        print(f"{key}: {value}")
