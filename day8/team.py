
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
    """
    The supervisor decides which agent should work next.
    """

    message = state.get("message", "").lower().strip()
    completed = state.get("done", [])

    # Stop after a completed operation or marketing task.
    if (
        "operations" in completed
        or "decline" in completed
        or "marketing" in completed
    ):
        return {"next": "FINISH"}

    # After Sales, send complete rental requests for approval.
    if state.get("order") and "approved" not in state:
        return {"next": "owner_approval"}

    # If there is no complete rental request, finish the task.
    if "sales" in completed:
        return {"next": "FINISH"}

    # Route promotional requests to Marketing.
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

    # Normal customer enquiries go to Sales.
    return {"next": "sales"}


# -----------------------------------
# 3. ROUTING FUNCTION
# -----------------------------------

def route(state: TeamState) -> str:
    return state.get("next", "FINISH")


# -----------------------------------
# 4. OWNER APPROVAL ROUTING
# -----------------------------------

def after_approval(state: TeamState) -> str:
    if state.get("approved") is True:
        return "operations"

    return "decline"


# -----------------------------------
# 5. BUILD THE WORKFLOW
# -----------------------------------

workflow = StateGraph(TeamState)

# Register all agents and supervisor.
workflow.add_node("supervisor", supervisor)
workflow.add_node("sales", sales)
workflow.add_node("marketing", marketing)
workflow.add_node("owner_approval", owner_approval)
workflow.add_node("operations", operations)
workflow.add_node("decline", decline)


# Start with the supervisor.
workflow.add_edge(START, "supervisor")


# Supervisor chooses the next agent.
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


# Sales reports back to the supervisor.
workflow.add_edge("sales", "supervisor")


# Marketing reports back to the supervisor.
workflow.add_edge("marketing", "supervisor")


# Owner approval determines the next step.
workflow.add_conditional_edges(
    "owner_approval",
    after_approval,
    {
        "operations": "operations",
        "decline": "decline"
    }
)


# Operations and decline report back to supervisor.
workflow.add_edge("operations", "supervisor")
workflow.add_edge("decline", "supervisor")


# -----------------------------------
# 6. COMPILE WITH CHECKPOINTING
# -----------------------------------

memory = InMemorySaver()

graph = workflow.compile(checkpointer=memory)
