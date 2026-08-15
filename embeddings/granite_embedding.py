import requests

from config import (
    OLLAMA_BASE_URL,
    EMBEDDING_MODEL
)

class GraniteEmbedding:
    def __init__(self):
        self.url = (f"{OLLAMA_BASE_URL}/api/embeddings")

    def embed(self, text):
        response = requests.post(
            self.url,
            json={
                "model": EMBEDDING_MODEL,
                "prompt": text
            }
        )

        response.raise_for_status()
        return response.json()["embedding"]

    def batch_embed(self, texts):
        vectors = []
        for text in texts:
            vectors.append(
                self.embed(text)
            )
        return vectors