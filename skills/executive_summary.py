import dspy
from skills.signature import (ExecutiveSummary)

class ExecutiveSummaryModule(dspy.Module):

    def __init__(self):
        super().__init__()
        self.predict = (dspy.Predict(ExecutiveSummary))

    def forward(self, context, content):
        return self.predict(context=context, content=content)