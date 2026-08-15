import dspy

class TicketQA(dspy.Signature):
    context = dspy.InputField()
    question = dspy.InputField()
    answer = dspy.OutputField(desc="Answer the user's question using context.")


class ResolutionRecommendation(dspy.Signature):
    context = dspy.InputField()
    incident = dspy.InputField()
    recommendation = dspy.OutputField(desc="Recommended resolution steps.")


class RCAAnalysis(dspy.Signature):
    context = dspy.InputField()
    incident = dspy.InputField()
    root_cause = dspy.OutputField(desc="Likely root cause.")


class ExecutiveSummary(dspy.Signature):
    context = dspy.InputField()
    content = dspy.InputField()
    summary = dspy.OutputField(desc="Executive level summary.")