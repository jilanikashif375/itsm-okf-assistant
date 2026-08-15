import dspy
from skills.signature import (TicketQA)

class TicketQAModule(dspy.Module):

    def __init__(self):
        super().__init__()
        self.qa = dspy.Predict(TicketQA)

    def forward(self, context, question):
        return self.qa(context=context, question=question)