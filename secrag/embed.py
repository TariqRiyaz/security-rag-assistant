"""Search method 2: vectors ("shelving by meaning").

An embedding turns text into a list of numbers. Texts with similar meaning get
similar numbers, so we can compare them with cosine similarity
(1.0 = pointing the same way, 0 = unrelated).

Two embedders, same interface:
  TfidfEmbedder  - word-count vectors. Needs no install and runs in CI.
                   A stand-in: it matches shared words, NOT meaning.
  OllamaEmbedder - real embeddings from a local model (nomic-embed-text).
                   Matches meaning, e.g. "account takeover" ~ "compromised credentials".
"""
import json
import math
import urllib.request
from collections import Counter

from .text import tokenize


def cosine(a, b):
    """Cosine similarity for sparse dicts or dense lists."""
    if isinstance(a, dict):
        dot = sum(v * b.get(k, 0.0) for k, v in a.items())
        na = math.sqrt(sum(v * v for v in a.values()))
        nb = math.sqrt(sum(v * v for v in b.values()))
    else:
        dot = sum(x * y for x, y in zip(a, b))
        na = math.sqrt(sum(x * x for x in a))
        nb = math.sqrt(sum(y * y for y in b))
    return dot / (na * nb) if na and nb else 0.0


class TfidfEmbedder:
    name = "tfidf"

    def fit(self, documents):
        df = Counter(t for d in documents for t in set(tokenize(d)))
        n = len(documents)
        self.idf = {t: math.log((1 + n) / (1 + f)) + 1 for t, f in df.items()}
        return self

    def _vec(self, text):
        tf = Counter(tokenize(text))
        return {t: c * self.idf[t] for t, c in tf.items() if t in self.idf}

    def embed_documents(self, documents):
        return [self._vec(d) for d in documents]

    def embed_query(self, query):
        return self._vec(query)


class OllamaEmbedder:
    """nomic-embed-text expects task prefixes, so documents and questions land in the same space."""

    def __init__(self, model="nomic-embed-text", host="http://localhost:11434"):
        self.model, self.host = model, host
        self.name = f"ollama-{model}"

    def fit(self, documents):
        return self

    def _embed(self, texts):
        payload = json.dumps({"model": self.model, "input": texts}).encode()
        req = urllib.request.Request(f"{self.host}/api/embed", data=payload,
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=300) as resp:
            return json.loads(resp.read())["embeddings"]

    def embed_documents(self, documents):
        return self._embed([f"search_document: {d}" for d in documents])

    def embed_query(self, query):
        return self._embed([f"search_query: {query}"])[0]
