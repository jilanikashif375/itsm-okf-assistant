import os
import pickle

import faiss
import numpy as np

from config import (
    VECTOR_DB_PATH,
    FAISS_INDEX_FILE,
    METADATA_FILE
)

from ingestion.okf_loader import (OKFLoader)
from ingestion.document_builder import (DocumentBuilder)
from embeddings.granite_embedding import (GraniteEmbedding)


def main():

    print("\nLoading OKF Documents...")
    loader = OKFLoader()

    docs = loader.load_documents()
    print(f"Loaded {len(docs)} docs")
    print("\nBuilding Chunks...")

    builder = DocumentBuilder()

    nodes = builder.build(docs)
    print(f"Created {len(nodes)} chunks")

    embedder = GraniteEmbedding()

    print("\nGenerating Embeddings...")

    texts = [
        node["chunk"]
        for node in nodes
    ]

    vectors = embedder.batch_embed(texts)
    vectors = np.array(vectors, dtype=np.float32)
    faiss.normalize_L2(vectors)
    dimension = (vectors.shape[1])

    print(f"Embedding dimension: " f"{dimension}")

    index = faiss.IndexFlatIP(dimension)
    index.add(vectors)

    os.makedirs(VECTOR_DB_PATH, exist_ok=True)
    faiss.write_index(index, FAISS_INDEX_FILE)

    with open(METADATA_FILE, "wb") as f:
        pickle.dump(nodes, f)

    print("\nIndex saved.")
    print(f"Vectors: " f"{index.ntotal}")


if __name__ == "__main__":

    main()