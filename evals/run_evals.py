"""Evaluate retrieval and answers against labelled questions.

Run:  python -m evals.run_evals                          (no install, used in CI)
      python -m evals.run_evals --embedder ollama --llm ollama   (real local models)

Retrieval (measured separately from answers, so you know which part failed):
  recall@k - share of questions where a correct chunk is in the top k
  MRR      - mean reciprocal rank: 1 if the correct chunk is first, 0.5 if second, ...
Answers:
  refusal accuracy  - refuses the unanswerable questions AND answers the answerable ones
  citation validity - every [n] points to a source that was actually retrieved
  fact coverage     - the answer mentions the facts it must contain

Runs all three retrieval modes (keyword, vector, hybrid) and prints a comparison table.
Exits with code 1 if hybrid falls below the thresholds, which makes CI fail.
"""
import argparse
import json
import sys
from pathlib import Path

from secrag.answer import Assistant
from secrag.retrieve import retrieve

HERE = Path(__file__).parent


def evaluate(assistant, questions, k):
    answerable = [q for q in questions if q["answerable"]]
    recall = mrr = 0.0
    rows = []
    for q in answerable:
        ids = [h.chunk.id for h in retrieve(assistant.index, q["question"], assistant.mode, k)]
        rank = next((i + 1 for i, c in enumerate(ids) if c in q["expected"]), None)
        recall += rank is not None
        mrr += 1 / rank if rank else 0
        rows.append({"id": q["id"], "rank": rank, "retrieved": ids})

    refusal_ok = citation_ok = facts_ok = 0
    for q in questions:
        a = assistant.ask(q["question"])
        refusal_ok += a.refused != q["answerable"]
        if q["answerable"] and not a.refused:
            citation_ok += not a.warnings
            shown = (a.text + " " + " ".join(a.related_controls)).lower()
            facts_ok += all(f.lower() in shown for f in q["must_mention"])
    answered = sum(1 for q in answerable if not assistant.ask(q["question"]).refused) or 1
    n = len(answerable)
    return {
        "recall_at_k": recall / n, "mrr": mrr / n,
        "refusal_accuracy": refusal_ok / len(questions),
        "citation_validity": citation_ok / answered,
        "fact_coverage": facts_ok / answered,
    }, rows


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--embedder", default="tfidf", choices=["tfidf", "ollama"])
    p.add_argument("--llm", default="extractive", choices=["extractive", "ollama"])
    p.add_argument("--k", type=int, default=4)
    p.add_argument("--min-recall", type=float, default=0.85)
    p.add_argument("--min-refusal", type=float, default=0.90)
    args = p.parse_args()

    questions = json.loads((HERE / "questions.json").read_text())
    results, misses = {}, {}
    for mode in ("keyword", "vector", "hybrid"):
        assistant = Assistant(embedder=args.embedder, llm=args.llm, mode=mode, k=args.k)
        results[mode], rows = evaluate(assistant, questions, args.k)
        misses[mode] = [r for r in rows if r["rank"] != 1]

    n_ans = sum(q["answerable"] for q in questions)
    print(f"\n{len(questions)} questions ({n_ans} answerable, {len(questions) - n_ans} unanswerable)"
          f" · embedder={args.embedder} · llm={args.llm} · k={args.k}\n")
    cols = ["recall_at_k", "mrr", "refusal_accuracy", "citation_validity", "fact_coverage"]
    print(f"{'retrieval':<10}" + "".join(f"{c:>19}" for c in cols))
    for mode, r in results.items():
        print(f"{mode:<10}" + "".join(f"{r[c]:>19.2f}" for c in cols))

    print("\nHybrid: questions where the right chunk was not ranked first")
    for r in misses["hybrid"]:
        where = f"rank {r['rank']}" if r["rank"] else "not in top k"
        print(f"  {r['id']}: {where}  (got {', '.join(r['retrieved'][:2])})")

    out = HERE / "results"
    out.mkdir(exist_ok=True)
    (out / f"latest_{args.embedder}_{args.llm}.json").write_text(
        json.dumps({"results": results, "misses": misses}, indent=2))

    h = results["hybrid"]
    if h["recall_at_k"] < args.min_recall or h["refusal_accuracy"] < args.min_refusal:
        print(f"\nFAILED: hybrid recall@{args.k} {h['recall_at_k']:.2f} (min {args.min_recall}), "
              f"refusal accuracy {h['refusal_accuracy']:.2f} (min {args.min_refusal})")
        sys.exit(1)
    print(f"\nPASSED: hybrid recall@{args.k} {h['recall_at_k']:.2f}, refusal accuracy {h['refusal_accuracy']:.2f}")


if __name__ == "__main__":
    main()
