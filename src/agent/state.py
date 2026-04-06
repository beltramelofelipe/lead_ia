from typing import Annotated, TypedDict
from operator import add


class LeadState(TypedDict):
    messages: Annotated[list, add]
    lead_data: dict
    research_results: dict
    rag_context: str
    qualification: dict
    score: float
    routing_decision: str
    current_step: str
    error: str | None
