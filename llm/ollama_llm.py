import dspy

from config import (
    OLLAMA_BASE_URL,
    LLM_MODEL
)


def configure_llm():
    lm = dspy.LM(
        f"ollama_chat/{LLM_MODEL}", 
        api_base=OLLAMA_BASE_URL,
        cache=False
    )

    dspy.configure(lm=lm)
    return lm