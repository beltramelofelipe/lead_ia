import json
from typing import Literal

from langchain_groq import ChatGroq
from pydantic import BaseModel, Field

from src.agent.state import LeadState
from src.config.settings import get_settings


class LeadScore(BaseModel):
    score: float = Field(ge=0, le=10, description="Lead score 0-10")
    qualification: Literal["HOT", "WARM", "COLD"] = Field(description="Lead temperature")
    reasoning: str = Field(description="Why this score")
    pain_points: list[str] = Field(description="Identified pain points")
    recommended_action: str = Field(description="Next best action")
    confidence: float = Field(ge=0, le=1, description="Confidence level")


def score_node(state: LeadState) -> dict:
    settings = get_settings()
    llm = ChatGroq(
        model=settings.groq_model,
        temperature=settings.groq_temperature,
        api_key=settings.groq_api_key,
    )

    lead = state["lead_data"]
    research = state["research_results"]
    rag_context = state["rag_context"]

    scoring_prompt = f"""You are an expert B2B lead scorer.

Lead Information:
- Company: {lead.get('company_name')}
- Industry: {lead.get('industry')}
- Size: {lead.get('company_size')}
- Message: {lead.get('message')}

Research Data:
{json.dumps(research, indent=2)}

Qualification Criteria (from knowledge base):
{rag_context}

Score this lead from 0-10 and provide structured analysis."""

    structured_llm = llm.with_structured_output(LeadScore)
    result: LeadScore = structured_llm.invoke(scoring_prompt)

    return {
        "messages": [f"Lead scored: {result.score} ({result.qualification})"],
        "qualification": result.model_dump(),
        "score": result.score,
        "current_step": "route",
    }
