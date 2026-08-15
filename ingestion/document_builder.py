from ingestion.chunker import (
    TextChunker
)

class DocumentBuilder:

    def __init__(self):
        self.chunker = TextChunker()

    def build(self, documents):
        nodes = []
        node_id = 0

        for doc in documents:
            folder = (doc["file"].split("/")[-2])

            chunks = self.chunker.split(doc["text"])
            for chunk_num, chunk in enumerate(
                chunks
            ):
                nodes.append(
                    {
                        "id": node_id,
                        "file": doc["file"],
                        "title": doc["title"],
                        "category": folder,
                        "chunk": chunk,
                        "chunk_num": chunk_num,
                        "links": doc["links"]
                    }
                )
                node_id += 1

        return nodes