import dspy
from skills.signature import (RCAAnalysis)


class RCAModule(dspy.Module):

    def __init__(self):
        super().__init__()
        self.predict = (dspy.Predict(RCAAnalysis))

    def forward(self, context, incident):
        return self.predict(context=context, incident=incident)