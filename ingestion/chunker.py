from config import (
    CHUNK_SIZE,
    CHUNK_OVERLAP
)

class TextChunker:

    def __init__(self, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
        self.chunk_size = chunk_size
        self.overlap = overlap

    def split(self, text):
        chunks = []
        start = 0

        while start < len(text):
            end = (start + self.chunk_size)
            chunks.append(text[start:end])
            start += (self.chunk_size - self.overlap)
        return chunks