from pydantic import BaseModel
from typing import Literal


class LeadResponse(BaseModel):
    lead_id: str
    score: float
    qualification: Literal["HOT", "WARM", "COLD"]
    reasoning: str
    enrichment: dict
    recommended_action: str
    assigned_rep: str
    metadata: dict
