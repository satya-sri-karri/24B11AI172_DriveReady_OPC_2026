"""Day 7: Sales -> owner interrupt -> Operations or decline."""
from typing import Literal, TypedDict
from uuid import uuid4

from pydantic import BaseModel, Field, field_validator
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import START, END, StateGraph
from langgraph.types import interrupt
from tools import EQUIPMENT, get_model, save_rental


class RentalRequest(BaseModel):
    """Validated hand-off between Sales & Support and Operations."""
    customer: str = Field(min_length=1, description="Customer name")
    equipment: Literal["projector", "speaker", "microphone"]
    quantity: int = Field(ge=1, le=20)
    event_date: str = Field(min_length=1, description="Requested event date")
    venue: str = Field(min_length=1, description="Event venue")
    days: int = Field(ge=1, le=14, description="Rental duration in days")

    @field_validator("customer", "event_date", "venue")
    @classmethod
    def no_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("This field cannot be blank.")
        return value.strip()


class RentalState(TypedDict, total=False):
    message: str
    request: dict
    approved: bool
    reply: str


def sales(state: RentalState) -> dict:
    """Extract a draft rental request, without saving anything."""
    extractor = get_model().with_structured_output(RentalRequest)
    draft = extractor.invoke(
        "Extract only the event rental details explicitly supplied. "
        "Do not guess missing fields, dates, venue or equipment. "
        "Supported types: projector, speaker, microphone. "
        "Message: " + state["message"]
    )
    if not isinstance(draft, RentalRequest):
        draft = RentalRequest.model_validate(draft)
    record = draft.model_dump()
    record["request_id"] = uuid4().hex[:10].upper()
    record["daily_rate_inr"] = EQUIPMENT[draft.equipment]
    record["estimated_total_inr"] = (
        EQUIPMENT[draft.equipment] * draft.quantity * draft.days
    )
    return {"request": record}


def owner_approval(state: RentalState) -> dict:
    """Pause for the owner; perform no side effects before interrupt()."""
    answer = interrupt({
        "question": "Approve recording this rental request?",
        "request": state["request"],
    })
    return {"approved": str(answer).strip().lower() in ("yes", "y")}


def operations(state: RentalState) -> dict:
    """Only reachable via the owner-approved graph branch."""
    request = state["request"]
    save_rental(request)
    return {
        "reply": (
            f"Rental request {request['request_id']} recorded for "
            f"{request['customer']}: {request['quantity']} x "
            f"{request['equipment']} for {request['event_date']}. "
            f"Estimated rental: INR {request['estimated_total_inr']}. "
            "This is not a confirmed delivery or reservation."
        )
    }


def decline(state: RentalState) -> dict:
    """No record is written on rejection."""
    return {"reply": "The owner declined this request. Nothing was recorded."}


def route(state: RentalState) -> Literal["operations", "decline"]:
    return "operations" if state["approved"] else "decline"


builder = StateGraph(RentalState)
builder.add_node("sales", sales)
builder.add_node("owner_approval", owner_approval)
builder.add_node("operations", operations)
builder.add_node("decline", decline)
builder.add_edge(START, "sales")
builder.add_edge("sales", "owner_approval")
builder.add_conditional_edges(
    "owner_approval", route,
    {"operations": "operations", "decline": "decline"}
)
builder.add_edge("operations", END)
builder.add_edge("decline", END)
graph = builder.compile(checkpointer=InMemorySaver())
