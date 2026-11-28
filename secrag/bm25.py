"""Search method 1: keyword search with BM25 ("Ctrl+F, but smarter").

Two rules on top of plain word matching:
  - rare words count more (matching "4624" means far more than matching "account")
  - long chunks don't win just by being long
"""
import math
from collections import Counter

from .text import tokenize


class BM25:
    def __init__(self, documents, k1=1.5, b=0.75):
        self.k1, self.b = k1, b
        self.docs = [Counter(tokenize(d)) for d in documents]
        self.lengths = [sum(d.values()) for d in self.docs]
        self.avg_len = sum(self.lengths) / len(self.lengths)
        df = Counter(term for d in self.docs for term in d)
        n = len(self.docs)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}

    def score(self, query_terms, i):
        doc, length, s = self.docs[i], self.lengths[i], 0.0
        for t in query_terms:
            if t in doc:
                tf = doc[t]
                s += self.idf[t] * tf * (self.k1 + 1) / (tf + self.k1 * (1 - self.b + self.b * length / self.avg_len))
        return s

    def search(self, query, n=10):
        terms = tokenize(query)
        scored = [(i, self.score(terms, i)) for i in range(len(self.docs))]
        scored = [x for x in scored if x[1] > 0]
        return sorted(scored, key=lambda x: -x[1])[:n]
