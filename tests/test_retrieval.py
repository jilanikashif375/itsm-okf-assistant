##python3 -m tests.test_retrieval

from retrieval.hybrid_retriever import (
    HybridRetriever
)

retriever = (
    HybridRetriever()
)

questions = [
    "How do I reset password?",
    "What is P1 SLA?",
    "How does VPN work?",
    "What is ServiceNow?"
]

for q in questions:
    print("\n" + "="*80)
    print(f"\nQUESTION: {q}")

    results = (retriever.retrieve(q))
    for r in results:
        print("\nFILE:", r["node"]["file"])
        print("SCORE:", round(r["score"], 4))