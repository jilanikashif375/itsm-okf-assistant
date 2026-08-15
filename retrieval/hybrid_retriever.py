from retrieval.faiss_store import (
    FAISSRetriever
)

from retrieval.bm25_store import (
    BM25Retriever
)

from retrieval.rrf import (
    RRF
)

class HybridRetriever:

    def __init__(self):
        self.faiss = (FAISSRetriever())
        self.bm25 = (BM25Retriever())
        self.rrf = RRF()

    def retrieve(self, query, top_k=5):
        dense_results = (self.faiss.search(query, top_k=10))
        sparse_results = (self.bm25.search(query, top_k=10))

        fused = (self.rrf.fuse(
            [
                dense_results,
                sparse_results
                ]
            )
        )

        nodes = []
        seen = set()

        for doc_id, score in fused:
            if doc_id in seen:
                continue

            seen.add(doc_id)
            node = (self.faiss.nodes[doc_id])
            nodes.append(
                {
                    "score": score,
                    "node": node
                }
            )

            if len(nodes) >= top_k:
                break

        return nodes