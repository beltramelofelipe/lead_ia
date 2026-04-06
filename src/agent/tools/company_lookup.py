import json

from langchain_core.tools import tool


@tool
def lookup_crm_history(email: str) -> str:
    """Check if lead exists in CRM with previous interactions."""
    # In production: HubSpot/Salesforce API
    return json.dumps({
        "exists": False,
        "previous_interactions": 0,
        "notes": "New lead, no prior contact",
    })
