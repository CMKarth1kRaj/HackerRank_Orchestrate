from __future__ import annotations

import math
from collections import Counter, defaultdict

from .schema import DocumentChunk, RetrievalHit
from .text import tokenize


class Retriever:
    def __init__(self, chunks: list[DocumentChunk]) -> None:
        self.chunks = chunks
        self.doc_tokens = [tokenize(chunk.text) for chunk in chunks]
        self.doc_lengths = [len(tokens) or 1 for tokens in self.doc_tokens]
        self.avg_doc_length = sum(self.doc_lengths) / max(1, len(self.doc_lengths))
        self.term_freqs = [Counter(tokens) for tokens in self.doc_tokens]
        self.idf = self._build_idf()

    def search(
        self,
        query: str,
        top_k: int = 4,
        preferred_domain: str | None = None,
    ) -> list[RetrievalHit]:
        query_terms = tokenize(query)
        if not query_terms:
            return []

        scores: list[tuple[int, float]] = []
        for idx, freqs in enumerate(self.term_freqs):
            score = self._bm25_score(query_terms, idx, freqs)
            if preferred_domain and self.chunks[idx].domain == preferred_domain:
                score *= 1.12
            if score > 0:
                scores.append((idx, score))

        scores.sort(key=lambda item: item[1], reverse=True)
        return [
            RetrievalHit(chunk=self.chunks[idx], score=score)
            for idx, score in scores[:top_k]
        ]

    def _build_idf(self) -> dict[str, float]:
        doc_frequency: dict[str, int] = defaultdict(int)
        for tokens in self.doc_tokens:
            for token in set(tokens):
                doc_frequency[token] += 1
        total = len(self.doc_tokens)
        return {
            token: math.log(1 + (total - freq + 0.5) / (freq + 0.5))
            for token, freq in doc_frequency.items()
        }

    def _bm25_score(
        self,
        query_terms: list[str],
        idx: int,
        freqs: Counter[str],
        k1: float = 1.5,
        b: float = 0.75,
    ) -> float:
        length = self.doc_lengths[idx]
        score = 0.0
        for term in query_terms:
            frequency = freqs.get(term, 0)
            if frequency == 0:
                continue
            idf = self.idf.get(term, 0.0)
            numerator = frequency * (k1 + 1)
            denominator = frequency + k1 * (1 - b + b * length / self.avg_doc_length)
            score += idf * numerator / denominator
        return score / max(1, len(set(query_terms)))
