from llm.ollama_llm import (configure_llm)
from agent import (ITSMAgent)

configure_llm()
agent = ITSMAgent()

questions = [
    "How do I reset my password?",
    "Recommend fix for VPN issue",
    "What is root cause of VPN authentication failure?",
    "Executive summary of SLA policy"
]

for q in questions:
    print("\n" + "="*80)
    
    print("\nQUESTION:")
    print(q)

    answer = agent.ask(q)
    print("\nANSWER:")
    print(answer)