class RRF:

    def __init__(self, k=60):
        self.k = k

    def fuse(self, rankings):
        scores = {}
        for ranking in rankings:
            for rank, item in enumerate(ranking, start=1):
                doc_id = item["id"]
                score = (1 / (self.k + rank))
                scores[doc_id] = (
                    scores.get(doc_id, 0) + score
                )

        sorted_docs = sorted(
            scores.items(),
            key=lambda x: x[1],
            reverse=True
        )

        return sorted_docs