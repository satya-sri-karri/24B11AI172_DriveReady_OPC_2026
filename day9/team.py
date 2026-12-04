
from typing import TypedDict, Optional, Any

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver

from agents import (
    sales,
    marketing,
    owner_approval,
    operations,
    decline
)


# -----------------------------------
# 1. SHARED WORKFLOW STATE
# -----------------------------------

class TeamState(TypedDict, total=False):
    message: str
    reply: str
    order: dict
    approved: bool
    invoice: str
    post: str
    done: list[str]
    next: str


# -----------------------------------
# 2. SUPERVISOR
# -----------------------------------

def supervisor(state: TeamState) -> dict:

    message = state.get("message", "").lower().strip()
    completed = state.get("done", [])

    # Stop after terminal agents.
    if any(
        agent in completed
        for agent in ["operations", "decline", "marketing"]
    ):
        return {"next": "FINISH"}

    # Complete rental requests require owner approval.
    if state.get("order") and "approved" not in state:
        return {"next": "owner_approval"}

    # Sales has finished without a complete rental.
    if "sales" in completed:
        return {"next": "FINISH"}

    # Marketing requests.
    marketing_words = [
        "marketing",
        "promotional",
        "promotion",
        "social media",
        "advertisement",
        "advertising",
        "ad copy",
        "promotional post"
    ]

    if message.startswith("owner:") or any(
        word in message for word in marketing_words
    ):
        return {"next": "marketing"}

    return {"next": "sales"}


# -----------------------------------
# 3. ROUTING
# -----------------------------------

def route(state: TeamState) -> str:
    return state.get("next", "FINISH")


def after_approval(state: TeamState) -> str:

    if state.get("approved") is True:
        return "operations"

    return "decline"


# -----------------------------------
# 4. BUILD WORKFLOW
# -----------------------------------

workflow = StateGraph(TeamState)

workflow.add_node("supervisor", supervisor)
workflow.add_node("sales", sales)
workflow.add_node("marketing", marketing)
workflow.add_node("owner_approval", owner_approval)
workflow.add_node("operations", operations)
workflow.add_node("decline", decline)

workflow.add_edge(START, "supervisor")

workflow.add_conditional_edges(
    "supervisor",
    route,
    {
        "sales": "sales",
        "marketing": "marketing",
        "owner_approval": "owner_approval",
        "FINISH": END
    }
)

workflow.add_edge("sales", "supervisor")
workflow.add_edge("marketing", "supervisor")

workflow.add_conditional_edges(
    "owner_approval",
    after_approval,
    {
        "operations": "operations",
        "decline": "decline"
    }
)

workflow.add_edge("operations", "supervisor")
workflow.add_edge("decline", "supervisor")


# -----------------------------------
# 5. CHECKPOINTING
# -----------------------------------

memory = InMemorySaver()

graph = workflow.compile(checkpointer=memory)

print("EventNest LangGraph workflow initialized.")
