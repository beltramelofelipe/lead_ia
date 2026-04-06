from src.agent.state import LeadState
from src.agent.tools.crm_webhook import send_webhook


def route_node(state: LeadState) -> dict:
    score = state["score"]
    qual = state["qualification"]

    if score >= 8:
        channel = "sales-hot-leads"
    elif score >= 5:
        channel = "sales-nurture"
    else:
        channel = "marketing-cold"

    send_webhook.invoke({
        "channel": channel,
        "message": (
            f"New {qual['qualification']} lead: "
            f"{state['lead_data'].get('company_name')} "
            f"(Score: {score})"
        ),
    })

    return {
        "messages": [f"Lead routed to {channel}"],
        "routing_decision": channel,
        "current_step": "done",
    }
