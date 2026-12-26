"""R02: chấm riêng phần truy xuất và phần trả lời.

Chỉ truy xuất, không gọi model: python -m rag.evaluate
Cả phần trả lời: python -m rag.evaluate --answers
"""
import argparse

from common.llm import MODEL, ROOT
from rag.pipeline import NOT_FOUND, Index, answer, load_chunks

# (câu hỏi, đoạn đúng hoặc None nếu tài liệu không có, từ phải có trong câu trả lời)
QUESTIONS = [
    ("Ai duyệt quyền truy cập repo?", "onboarding#2", "tech lead"),
    ("Cài môi trường chạy lệnh nào?", "onboarding#3", "make setup"),
    ("Ngày đầu nhận laptop ở đâu?", "onboarding#1", "IT"),
    ("Phát hành production vào thứ mấy?", "release#1", "thứ Ba"),
    ("Điều kiện để được phát hành là gì?", "release#2", "regression"),
    ("Rollback phải xong trong bao lâu?", "release#3", "15 phút"),
    ("Bug mất tiền thuộc mức nào?", "testing#1", "High"),
    ("Có được dùng dữ liệu khách hàng thật ở qa không?", "testing#2", "không"),
    ("Load test tối đa bao nhiêu người dùng ảo?", "testing#3", "500"),
    ("Khi hệ thống mới lên gặp sự cố thì quay về bản cũ ra sao?", "release#3", "tag"),
    ("Chính sách nghỉ thai sản thế nào?", None, None),
    ("Lương tháng 13 trả ngày nào?", None, None),
]


def retrieval(index, k):
    rows = []
    for question, gold, _ in QUESTIONS:
        if gold:
            ids = [c["id"] for c in index.search(question, k)]
            rows.append((question, gold, ids.index(gold) + 1 if gold in ids else None))
    recall = sum(r[2] is not None for r in rows) / len(rows)
    mrr = sum(1 / r[2] for r in rows if r[2]) / len(rows)
    return recall, mrr, rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--answers", action="store_true")
    with_answers = parser.parse_args().answers
    index = Index(load_chunks())
    lines = ["| Chỉ số | Giá trị |", "| --- | --- |"]
    for k in (1, 3):
        recall, mrr, rows = retrieval(index, k)
        lines.append(f"| recall@{k} | {recall:.0%} |")
    lines.append(f"| MRR (k = 3) | {mrr:.2f} |")
    notes = [f"- Không tìm được: {q} (cần {gold})" for q, gold, rank in rows if rank is None]
    if with_answers:
        right = cited = abstained = false_abstain = 0
        for question, gold, must in QUESTIONS:
            res = answer(question, index)
            if gold is None:
                abstained += res["answer"] == NOT_FOUND
                continue
            false_abstain += res["answer"] == NOT_FOUND
            right += must.lower() in res["answer"].lower()
            cited += gold in res["sources"]
            if gold not in res["sources"]:
                notes.append(f"- Nguồn sai: {question} -> {res['sources']}")
        known = sum(g is not None for _, g, _ in QUESTIONS)
        lines += [f"| Trả lời đúng ý | {right}/{known} |", f"| Trích đúng đoạn | {cited}/{known} |",
                  f"| Từ chối đúng khi không có đáp án | {abstained}/{len(QUESTIONS) - known} |",
                  f"| Từ chối nhầm | {false_abstain}/{known} |"]
        lines.insert(0, f"Model {MODEL}\n")
    text = "\n".join(lines + ["", *notes])
    out = ROOT / "results" / "rag.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
