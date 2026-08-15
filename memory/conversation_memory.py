class ConversationMemory:

    def __init__(self):
        self.history = []

    def add(self, question, answer):
        self.history.append(
            {
                "question": question,
                "answer": answer
            }
        )

        if len(self.history) > 10:
            self.history = (self.history[-10:])

    def get_context(self):
        context = []
        for item in self.history:
            context.append(f"Q: {item['question']}")
            context.append(f"A: {item['answer']}")
        return "\n".join(context)