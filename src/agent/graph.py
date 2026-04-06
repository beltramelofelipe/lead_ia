from langgraph.graph import StateGraph, START, END

from src.agent.state import LeadState
from src.agent.nodes.research import research_node
from src.agent.nodes.qualify import qualify_node
from src.agent.nodes.score import score_node
from src.agent.nodes.route import route_node


def should_continue(state: LeadState) -> str:
    if state.get("error"):
        return END
    step_map = {
        "qualify": "qualify",
        "score": "score",
        "route": "route",
    }
    return step_map.get(state.get("current_step", ""), END)


def create_qualification_agent():
    builder = StateGraph(LeadState)

    builder.add_node("research", research_node)
    builder.add_node("qualify", qualify_node)
    builder.add_node("score", score_node)
    builder.add_node("route", route_node)

    builder.add_edge(START, "research")
    builder.add_conditional_edges("research", should_continue)
    builder.add_conditional_edges("qualify", should_continue)
    builder.add_conditional_edges("score", should_continue)
    builder.add_edge("route", END)

    return builder.compile()
