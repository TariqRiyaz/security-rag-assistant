"""Step 3b: find the best chunks with keyword, vector or hybrid search.

Hybrid search merges the two ranked lists with reciprocal rank fusion (RRF):
each chunk scores 1 / (60 + rank) in each list, and the scores are added.
Chunks ranked well by BOTH methods rise to the top. Ranks are used instead of
raw scores because BM25 scores and cosine similarities are on different scales.
"""
from dataclasses import dataclass

RRF_K = 60


@dataclass
class Hit:
    chunk: object
    score: float               # the score used for ranking in this mode
    similarity: float          # vector similarity to the question (used for refusal)
    keyword_rank: int | None
    vector_rank: int | None


def rrf(rank_lists, k=RRF_K):
    """rank_lists: lists of chunk indexes, best first. Returns {index: fused score}."""
    scores = {}
    for ranks in rank_lists:
        for rank, idx in enumerate(ranks, start=1):
            scores[idx] = scores.get(idx, 0.0) + 1.0 / (k + rank)
    return scores


def retrieve(index, query, mode="hybrid", k=4, pool=10, only=None):
    """only: optional filter on chunk metadata, e.g. lambda c: c.framework.startswith("ISO")."""
    sims = index.similarities(query)
    allowed = (lambda i: True) if only is None else (lambda i: only(index.chunks[i]))
    kw = [i for i, _ in index.keyword_search(query, len(index.chunks)) if allowed(i)][:pool]
    vec = [i for i, _ in index.vector_search(query, len(index.chunks), sims) if allowed(i)][:pool]
    kw_rank = {i: r for r, i in enumerate(kw, 1)}
    vec_rank = {i: r for r, i in enumerate(vec, 1)}

    if mode == "keyword":
        scored = [(i, 1.0 / r) for i, r in kw_rank.items()]
    elif mode == "vector":
        scored = [(i, sims[i]) for i in vec]
    elif mode == "hybrid":
        scored = list(rrf([kw, vec]).items())
    else:
        raise ValueError(f"unknown retrieval mode: {mode}")

    scored.sort(key=lambda x: -x[1])
    return [Hit(index.chunks[i], s, sims[i], kw_rank.get(i), vec_rank.get(i)) for i, s in scored[:k]]
