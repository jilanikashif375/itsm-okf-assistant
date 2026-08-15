import pickle

from rank_bm25 import BM25Okapi

from config import (
    METADATA_FILE,
    TOP_K
)


class BM25Retriever:

    def __init__(self):

        with open(METADATA_FILE, "rb") as f:
            self.nodes = pickle.load(f)

        self.corpus = [
            node["chunk"]
            for node in self.nodes
        ]

        self.tokenized = [
            doc.lower().split()
            for doc in self.corpus
        ]

        self.bm25 = BM25Okapi(self.tokenized)

    def search(self, query, top_k=TOP_K):
        tokens = (query.lower().split())
        scores = (self.bm25.get_scores(tokens))

        ranked = sorted(
            enumerate(scores),
            key=lambda x: x[1],
            reverse=True
        )

        results = []
        for idx, score in ranked[:top_k]:
            results.append(
                {
                    "id": idx,
                    "score": float(score),
                    "node":
                    self.nodes[idx]
                }
            )
        return results