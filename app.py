from llm.ollama_llm import (configure_llm)
from agent import (ITSMAgent)

configure_llm()

agent = ITSMAgent()

print("\nITSM OKF Assistant")
print("Type exit to quit\n")

while True:

    question = input("Ask: ")
    if (question.lower() == "exit"):
        break

    result = agent.ask(question)
    
    print("\nANSWER")
    print(result["answer"])

    print("\nCONFIDENCE:")
    print(result["confidence"])

    print("\nSOURCES:")
    for source in set(result["sources"]):
        print("-", source)

    print("\n" + "=" * 80)