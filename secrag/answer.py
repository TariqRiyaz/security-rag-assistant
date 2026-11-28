"""Step 5: the full pipeline, plus the safety checks.

question -> retrieve top chunks -> refuse if nothing relevant -> generate -> check citations

Safety checks:
  refusal threshold - if even the best chunk is a weak match, say "not in my sources"
                      instead of letting the model guess
  citation check    - every [n] must point to a chunk that was actually retrieved
"""
import re
from pathlib import Path
from dataclasses import dataclass, field

from .embed import OllamaEmbedder, TfidfEmbedder
from .generate import REFUSAL, ExtractiveGenerator, OllamaGenerator
from .index import KnowledgeIndex, searchable_text
from .retrieve import retrieve
from .text import tokenize

# Minimum vector similarity of the best chunk. Tuned with the evals for TF-IDF.
# Real embeddings use a different scale: re-tune with `python -m evals.run_evals --embedder ollama`.
DEFAULT_THRESHOLDS = {"tfidf": 0.15, "ollama": 0.50}
# Word-count vectors cannot judge meaning, so in TF-IDF mode we also require that enough
# of the question's important words appear in the retrieved chunks.
MIN_COVERAGE = {"tfidf": 0.45, "ollama": 0.0}
CITATION_RE = re.compile(r"\[(\d+(?:\s*,\s*\d+)*)\]")


@dataclass
class Answer:
    question: str
    text: str
    refused: bool
    sources: list = field(default_factory=list)
    related_controls: list = field(default_factory=list)
    warnings: list = field(default_factory=list)
    hits: list = field(default_factory=list)


def cited_numbers(text):
    nums = set()
    for group in CITATION_RE.findall(text):
        nums.update(int(n) for n in group.split(","))
    return nums


def check_citations(text, n_sources):
    """Return a list of problems with the answer's citations."""
    if REFUSAL in text:
        return []
    cited = cited_numbers(text)
    problems = []
    if not cited:
        problems.append("answer has no citations")
    bad = sorted(n for n in cited if n < 1 or n > n_sources)
    if bad:
        problems.append(f"cites sources that were not retrieved: {bad}")
    return problems


class Assistant:
    def __init__(self, knowledge_base=None, embedder="tfidf", llm="extractive",
                 mode="hybrid", k=4, min_similarity=None, embed_model=None, llm_model=None):
        emb = TfidfEmbedder() if embedder == "tfidf" else OllamaEmbedder(model=embed_model or "nomic-embed-text")
        kb = knowledge_base or Path(__file__).resolve().parent.parent / "knowledge_base"
        self.index = KnowledgeIndex.from_directory(kb, emb, cache_dir=Path(kb).parent / ".cache")
        self.generator = (ExtractiveGenerator(self.index.bm25.idf) if llm == "extractive"
                          else OllamaGenerator(model=llm_model or "llama3.1:8b"))
        self.mode, self.k = mode, k
        self.min_similarity = min_similarity if min_similarity is not None else DEFAULT_THRESHOLDS[embedder]
        self.min_coverage = MIN_COVERAGE[embedder]

    def coverage(self, question, hits):
        """Share of the question's important words (weighted by rarity) found in the retrieved chunks."""
        idf = self.index.bm25.idf
        terms = set(tokenize(question))
        found = set(tokenize(" ".join(searchable_text(h.chunk) for h in hits)))
        total = sum(idf.get(t, 2.0) for t in terms)   # words the knowledge base never uses still count
        return sum(idf.get(t, 2.0) for t in terms & found) / total if total else 0.0

    def map_controls(self, question, hits, n=3):
        """Find the ISO 27001 controls that relate to what was retrieved.

        A second search, filtered to the control map only, using the question plus the
        best chunk's text. This is metadata filtering plus query expansion.
        """
        top = hits[0].chunk
        query = f"{question} {top.section} {top.text}"
        is_iso = lambda c: c.framework.startswith("ISO")
        found = retrieve(self.index, query, self.mode, n, only=is_iso)
        already = {h.chunk.id for h in hits}
        return [h for h in found if h.chunk.id not in already]

    def ask(self, question):
        hits = retrieve(self.index, question, self.mode, self.k)
        best = max((h.similarity for h in hits), default=0.0)
        cov = self.coverage(question, hits) if hits else 0.0
        if best < self.min_similarity or cov < self.min_coverage:
            return Answer(question, REFUSAL, True, hits=hits,
                          warnings=[f"no relevant sources (best similarity {best:.2f}, word coverage {cov:.2f})"])

        text = self.generator.generate(question, hits)
        all_hits = hits + self.map_controls(question, hits)
        sources = [{"n": n, "id": h.chunk.id, "source": h.chunk.source, "section": h.chunk.section}
                   for n, h in enumerate(all_hits, 1)]
        controls = [f"{h.chunk.section} [{n}]" for n, h in enumerate(all_hits, 1)
                    if h.chunk.framework.startswith("ISO")]
        return Answer(question, text, REFUSAL in text, sources, controls,
                      check_citations(text, len(all_hits)), all_hits)
