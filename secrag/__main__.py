"""Command line: python -m secrag "your question" [options]"""
import argparse

from .answer import Assistant


def main():
    p = argparse.ArgumentParser(description="Ask the security knowledge assistant a question.")
    p.add_argument("question")
    p.add_argument("--retrieval", default="hybrid", choices=["hybrid", "keyword", "vector"])
    p.add_argument("--embedder", default="tfidf", choices=["tfidf", "ollama"])
    p.add_argument("--llm", default="extractive", choices=["extractive", "ollama"])
    p.add_argument("--k", type=int, default=4, help="number of chunks to retrieve")
    p.add_argument("--show-chunks", action="store_true", help="print the retrieved chunks and their ranks")
    args = p.parse_args()

    a = Assistant(embedder=args.embedder, llm=args.llm, mode=args.retrieval, k=args.k).ask(args.question)

    print(f"\n{a.text}\n")
    if a.related_controls:
        print("Related ISO 27001 controls:")
        for c in a.related_controls:
            print(f"  - {c}")
        print()
    if a.sources:
        print("Sources:")
        for s in a.sources:
            print(f"  [{s['n']}] {s['source']} - {s['section']}")
    if args.show_chunks:
        print("\nRetrieved chunks:")
        for n, h in enumerate(a.hits, 1):
            step = "question search" if n <= args.k else "control mapping"
            print(f"  [{n}] {h.chunk.id:<45} similarity={h.similarity:.2f} "
                  f"keyword_rank={h.keyword_rank} vector_rank={h.vector_rank}  ({step})")
    for w in a.warnings:
        print(f"\nWarning: {w}")


if __name__ == "__main__":
    main()
