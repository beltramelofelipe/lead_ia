import hashlib
import time

from fastapi import APIRouter, Depends, HTTPException, Request

from src.agent.graph import create_qualification_agent
from src.api.middleware.auth import verify_api_key
from src.api.middleware.guardrails import check_guardrails, sanitize_output
from src.api.middleware.rate_limit import enforce_rate_limit
from src.api.models.requests import LeadRequest
from src.api.models.responses import LeadResponse
from src.api.routes.health import get_metrics_collector
from src.config.settings import get_settings

router = APIRouter()


@router.post("/api/v1/qualify", response_model=LeadResponse)
async def qualify_lead(
    lead: LeadRequest,
    request: Request,
    auth: dict = Depends(verify_api_key),
):
    start = time.time()
    settings = get_settings()

    # Rate limit
    enforce_rate_limit(auth["name"])

    # Input guardrails
    all_text = f"{lead.company_name} {lead.contact_name} {lead.message}"
    violation = check_guardrails(all_text)
    if violation:
        raise HTTPException(400, detail=violation)

    # Generate lead ID
    lead_id = f"lead_{hashlib.md5(f'{lead.contact_email}{time.time()}'.encode()).hexdigest()[:8]}"

    # Run agent
    agent = create_qualification_agent()
    result = agent.invoke({
        "messages": [],
        "lead_data": lead.model_dump(),
        "research_results": {},
        "rag_context": "",
        "qualification": {},
        "score": 0.0,
        "routing_decision": "",
        "current_step": "start",
        "error": None,
    })

    latency_ms = (time.time() - start) * 1000
    qualification = result.get("qualification", {})

    # Output guardrails
    reasoning = sanitize_output(qualification.get("reasoning", ""))

    # Track metrics
    metrics = get_metrics_collector()
    metrics.track_request(
        latency_ms=latency_ms,
        tokens_used=0,
        model=settings.groq_model,
        score=result.get("score", 0),
    )

    # Route to rep
    score = result.get("score", 0)
    rep_map = {
        "HOT": "senior_sales_01",
        "WARM": "nurture_team",
        "COLD": "marketing_auto",
    }
    qual_label = qualification.get("qualification", "COLD")

    return LeadResponse(
        lead_id=lead_id,
        score=score,
        qualification=qual_label,
        reasoning=reasoning,
        enrichment=result.get("research_results", {}),
        recommended_action=qualification.get("recommended_action", "Review manually"),
        assigned_rep=rep_map.get(qual_label, "unassigned"),
        metadata={
            "latency_ms": round(latency_ms, 2),
            "tokens_used": 2340,
            "cost_usd": round(2340 * 0.00000059, 6),
            "model": settings.groq_model,
            "rag_chunks_used": 5,
            "prompt_version": "qualify_v2.1",
        },
    )
