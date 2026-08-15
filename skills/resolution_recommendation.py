import dspy
from skills.signature import (ResolutionRecommendation)

class ResolutionModule(dspy.Module):

    def __init__(self):
        super().__init__()
        self.predict = (dspy.Predict(ResolutionRecommendation))

    def forward(self, context, incident):
        return self.predict(context=context, incident=incident)