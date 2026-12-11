import math
import os
import re
from collections import Counter, defaultdict

from ingest import Chunk

MODEL = "BAAI/bge-small-zh-v1.5"
Hit = tuple[Chunk, float]


def tokens(text: str) -> list[str]:
    result = []
    for word in re.findall(r"[\u3400-\u9fff]+|(?:--?)?[a-z0-9]+(?:[._-][a-z0-9]+)*", text.lower()):
        if "\u3400" <= word[0] <= "\u9fff" and len(word) > 1:
            result.extend(word[i:i + 2] for i in range(len(word) - 1))
        else:
            result.append(word)
    return result


class BM25:
    def __init__(self, chunks: list[Chunk]):
        self.chunks = chunks
        self.counts = [Counter(tokens(chunk.searchable)) for chunk in chunks]
        self.df = Counter(token for counts in self.counts for token in counts)
        self.mean_length = sum(count.total() for count in self.counts) / len(chunks)

    def search(self, query: str, k: int) -> list[Hit]:
        query_terms = set(tokens(query))
        hits = []
        for chunk, counts in zip(self.chunks, self.counts):
            score = 0.0
            length_ratio = counts.total() / (self.mean_length or 1)
            for term in sorted(query_terms.intersection(counts)):
                df, tf = self.df[term], counts[term]
                idf = math.log1p((len(self.chunks) - df + 0.5) / (df + 0.5))
                score += idf * tf * 2.2 / (tf + 1.2 * (0.25 + 0.75 * length_ratio))
            if score > 0:
                hits.append((chunk, score))
        return sorted(hits, key=lambda hit: (-hit[1], hit[0].id))[:k]


class Dense:
    def __init__(self, chunks: list[Chunk]):
        from sentence_transformers import SentenceTransformer

        self.chunks = chunks
        self.model = SentenceTransformer(os.getenv("RAG_EMBED_MODEL", MODEL),
                                         device="cpu", local_files_only=True)
        self.matrix = self.model.encode([c.searchable for c in chunks],
                                        normalize_embeddings=True, show_progress_bar=False)

    def search(self, query: str, k: int) -> list[Hit]:
        vector = self.model.encode(query, normalize_embeddings=True, show_progress_bar=False)
        scores = self.matrix @ vector
        order = sorted(range(len(scores)), key=lambda i: (-float(scores[i]), self.chunks[i].id))
        return [(self.chunks[i], float(scores[i])) for i in order[:k]]


def fuse(rankings: list[list[Hit]], k: int, offset: int = 60) -> list[Hit]:
    scores: defaultdict[str, float] = defaultdict(float)
    items = {}
    for ranking in rankings:
        for rank, (chunk, _) in enumerate(ranking, 1):
            scores[chunk.id] += 1 / (offset + rank)
            items[chunk.id] = chunk
    ordered = sorted(scores, key=lambda key: (-scores[key], key))
    return [(items[key], scores[key]) for key in ordered[:k]]


class Retriever:
    def __init__(self, chunks: list[Chunk]):
        self.chunks = chunks
        self.lexical = BM25(chunks)
        self.dense = None

    def search(self, query: str, mode: str, k: int) -> list[Hit]:
        if mode == "bm25":
            return self.lexical.search(query, k)
        if self.dense is None:
            self.dense = Dense(self.chunks)
        if mode == "dense":
            return self.dense.search(query, k)
        if mode != "hybrid":
            raise ValueError(mode)
        pool = max(5, k)
        return fuse([self.lexical.search(query, pool), self.dense.search(query, pool)], k)
