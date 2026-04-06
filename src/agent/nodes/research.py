import json

from src.agent.state import LeadState
from src.agent.tools.web_search import search_company
from src.agent.tools.company_lookup import lookup_crm_history


def research_node(state: LeadState) -> dict:
    lead = state["lead_data"]

    company_info = search_company.invoke(lead.get("company_name", ""))
    crm_info = lookup_crm_history.invoke(lead.get("contact_email", ""))

    return {
        "messages": [f"Research completed for {lead.get('company_name')}"],
        "research_results": {
            "company": json.loads(company_info),
            "crm": json.loads(crm_info),
        },
        "current_step": "qualify",
    }
