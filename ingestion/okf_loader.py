import os
import re
from config import OKF_PATH

class OKFLoader:

    def __init__(self):
        self.path = OKF_PATH

    def extract_links(self, text):
        pattern = r"\[\[(.*?)\]\]"
        return re.findall(pattern, text)

    def load_documents(self):
        documents = []
        for root, _, files in os.walk(self.path):
            for file in files:
                if not file.endswith(".md"):
                    continue

                filepath = os.path.join(root, file)
                with open(filepath, "r", encoding="utf-8") as f:
                    text = f.read()

                documents.append(
                    {
                        "file": filepath,
                        "title": file,
                        "links":
                        self.extract_links(text),
                        "text": text
                    }
                )
        return documents