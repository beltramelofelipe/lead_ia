from src.agent.state import LeadState
from src.rag.pipeline import RAGPipeline


def qualify_node(state: LeadState) -> dict:
    rag = RAGPipeline()
    lead = state["lead_data"]
    research = state["research_results"]

    query = (
        f"What are the qualification criteria for a "
        f"{research['company']['industry']} company with "
        f"{research['company']['size']}? "
        f"Their need: {lead.get('message', 'N/A')}"
    )

    result = rag.query(query)

    return {
        "messages": [f"RAG query completed in {result['latency_ms']}ms"],
        "rag_context": result["answer"],
        "current_step": "score",
    }
