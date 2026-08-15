import pickle
from config import (METADATA_FILE)


class OKFGraph:
    def __init__(self):
        with open(METADATA_FILE, "rb") as f:
            self.nodes = pickle.load(f)

    def expand(self, retrieved_nodes, max_links=1):
        linked_nodes = []
        titles = {}

        for node in self.nodes:
            title = (node["title"].replace(".md", ""))
            titles[title] = node

        for result in retrieved_nodes:
            linked_nodes.append(result)
            links = (result["node"].get("links", []))

            for link in links[:max_links]:
                if link in titles:
                    linked_nodes.append(
                        {
                            "score": result["score"] * 0.5,
                            "node": titles[link]
                        }
                    )

        return linked_nodes