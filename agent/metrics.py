"""A03: pass@k và pass^k từ kết quả nhiều lần chạy của mỗi nhiệm vụ."""
from math import comb


def pass_at_k(successes, trials, k):
    """Xác suất có ít nhất một lần đạt trong k lần, ước lượng từ trials lần đã chạy."""
    if not 1 <= k <= trials:
        raise ValueError("cần 1 <= k <= trials")
    return 1 - comb(trials - successes, k) / comb(trials, k)


def pass_hat_k(successes, trials, k):
    """Xác suất cả k lần đều đạt."""
    if not 1 <= k <= trials:
        raise ValueError("cần 1 <= k <= trials")
    return comb(successes, k) / comb(trials, k)


def table(results, k):
    """results: {nhiệm vụ: [True, False, ...]}"""
    lines = [f"| Nhiệm vụ | Đạt | pass@{k} | pass^{k} |", "| --- | --- | --- | --- |"]
    for name, runs in results.items():
        s, n = sum(runs), len(runs)
        lines.append(f"| {name} | {s}/{n} | {pass_at_k(s, n, k):.0%} | {pass_hat_k(s, n, k):.0%} |")
    return "\n".join(lines)
