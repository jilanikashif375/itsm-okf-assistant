from graph.okf_graph import (OKFGraph)
from router.skill_router import (SkillRouter)
from retrieval.hybrid_retriever import (HybridRetriever)
from memory.conversation_memory import (ConversationMemory)

from utils.confidence import (confidence_score)

from skills.rca_analysis import (RCAModule)
from skills.ticket_qa import (TicketQAModule)
from skills.executive_summary import (ExecutiveSummaryModule)
from skills.resolution_recommendation import (ResolutionModule)

from config import (TOPK_FUSED, GRAPH_EXPANSION_LIMIT, TOPK_CONTEXT)

class ITSMAgent:

    def __init__(self):
        self.graph = (OKFGraph())
        self.router = (SkillRouter())
        self.retriever = (HybridRetriever())
        self.memory = (ConversationMemory())

        self.rca = (RCAModule())
        self.qa = (TicketQAModule())
        self.resolution = (ResolutionModule())
        self.summary = (ExecutiveSummaryModule())


    def retrieve_context(self, query):
        docs = self.retriever.retrieve(query, top_k=TOPK_FUSED)
        docs = self.graph.expand(docs, max_links=GRAPH_EXPANSION_LIMIT)
        docs = sorted(
            docs,
            key=lambda x: x["score"],
            reverse=True
        )

        docs = docs[:TOPK_CONTEXT]
        context = "\n\n".join(
            [
                d["node"]["chunk"]
                for d in docs
            ]
        )
        return context, docs
    

    def get_top_sources(self, docs, limit=3):
        seen = set()
        sources = []

        for d in docs:
            source = d["node"]["file"]
            if source not in seen:
                seen.add(source)
                sources.append(source)

            if len(sources) >= limit:
                break

        return sources


    def ask(self, query):
        skill = (self.router.route(query))
        memory_context = (self.memory.get_context())
        retrieved_context, docs = (self.retrieve_context(query))

        final_context = f"""
        Conversation History:
        {memory_context}

        Knowledge Context:
        {retrieved_context}
        """

        if skill == "qa":
            result = self.qa(context=final_context, question=query)
            answer = result.answer

        elif skill == "resolution":
            result = self.resolution(context=final_context, incident=query)
            answer = (result.recommendation)

        elif skill == "rca":
            result = self.rca(context=final_context, incident=query)
            answer = (result.root_cause)

        else:
            result = self.summary(context=final_context, content=query)
            answer = (result.summary)

        self.memory.add(query, answer)

        return {
            "answer": answer,
            "sources": self.get_top_sources(docs, 3),
            "confidence": confidence_score(docs)
        }