
# def confidence_score(retrieved_docs):
#     if not retrieved_docs:
#         return 0

#     total = sum(
#         doc["score"]
#         for doc in retrieved_docs
#     )

#     score = (total / len(retrieved_docs))
#     return round(score * 100, 2)


def confidence_score(docs):
    if not docs:
        return 0

    max_score = max(
        d["score"]
        for d in docs
    )

    return round(min(max_score * 100, 100), 2)