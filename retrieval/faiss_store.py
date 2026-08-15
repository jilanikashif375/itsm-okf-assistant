import pickle
import faiss
import numpy as np

from config import (
    FAISS_INDEX_FILE,
    METADATA_FILE,
    TOP_K
)

from embeddings.granite_embedding import (
    GraniteEmbedding
)

class FAISSRetriever:

    def __init__(self):
        self.embedder = GraniteEmbedding()
        self.index = faiss.read_index(FAISS_INDEX_FILE)

        with open(METADATA_FILE, "rb") as f:
            self.nodes = pickle.load(f)

    def search(self, query, top_k=TOP_K):
        vector = np.array(
            [
                self.embedder.embed(query)
            ],
            dtype=np.float32
        )

        faiss.normalize_L2(vector)
        scores, ids = self.index.search(vector, top_k)

        results = []
        for score, idx in zip(
            scores[0],
            ids[0]
        ):
            results.append(
                {
                    "id": idx,
                    "score": float(score),
                    "node":
                    self.nodes[idx]
                }
            )

        return results