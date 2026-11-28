"""Step 3: make the chunks searchable.

The index holds every chunk, a BM25 keyword index, and a vector for every chunk.
Real embeddings are slow to compute, so they are cached in .cache/ and only
rebuilt when the knowledge base changes.
"""
import hashlib
import json
from pathlib import Path

from .bm25 import BM25
from .chunker import load_knowledge_base
from .embed import cosine


def searchable_text(chunk):
    # The framework and section title are included, so "ISO 27001 5.26" or "T1110" find the right chunk.
    return f"{chunk.framework}. {chunk.section}. {chunk.text}"


class KnowledgeIndex:
    def __init__(self, chunks, embedder, cache_dir=None):
        self.chunks = chunks
        self.embedder = embedder
        texts = [searchable_text(c) for c in chunks]
        self.bm25 = BM25(texts)
        embedder.fit(texts)
        self.vectors = self._load_or_embed(texts, cache_dir)

    def _load_or_embed(self, texts, cache_dir):
        if cache_dir is None or self.embedder.name == "tfidf":
            return self.embedder.embed_documents(texts)
        key = hashlib.sha256((self.embedder.name + "\n".join(texts)).encode()).hexdigest()[:16]
        path = Path(cache_dir) / f"index_{self.embedder.name}_{key}.json"
        if path.exists():
            return json.loads(path.read_text())
        vectors = self.embedder.embed_documents(texts)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(vectors))
        return vectors

    @classmethod
    def from_directory(cls, directory, embedder, cache_dir=".cache"):
        return cls(load_knowledge_base(directory), embedder, cache_dir)

    def keyword_search(self, query, n=10):
        return self.bm25.search(query, n)

    def similarities(self, query):
        q = self.embedder.embed_query(query)
        return [cosine(q, v) for v in self.vectors]

    def vector_search(self, query, n=10, sims=None):
        sims = sims if sims is not None else self.similarities(query)
        ranked = sorted(enumerate(sims), key=lambda x: -x[1])
        return [x for x in ranked if x[1] > 0][:n]
