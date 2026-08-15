class SkillRouter:

    def route(self, query):
        q = query.lower()
        if any(
            x in q
            for x in [
                "root cause",
                "rca",
                "why did"
            ]
        ):
            return "rca"

        if any(
            x in q
            for x in [
                "recommend",
                "fix",
                "resolve",
                "solution"
            ]
        ):
            return "resolution"

        if any(
            x in q
            for x in [
                "summary",
                "summarize",
                "executive"
            ]
        ):
            return "summary"

        return "qa"