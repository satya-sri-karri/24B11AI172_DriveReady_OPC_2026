"""Day 6: LangGraph routing for EventNest AI.
Requires: pip install -U langgraph langchain-groq pydantic
Set GROQ_API_KEY in your environment before running.
"""
import csv
import os
import re
from pathlib import Path
from typing import Literal, TypedDict

from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, START, END
from pydantic import BaseModel, Field

DATA_FILE = Path(__file__).resolve().parent / "inventory_template.csv"
MODEL_NAME = os.getenv("EVENTNEST_MODEL", "openai/gpt-oss-20b")


def get_key():
    if os.getenv("GROQ_API_KEY"):
        return
    try:
        from google.colab import userdata
        token = userdata.get("GROQ_API_KEY")
        if token:
            os.environ["GROQ_API_KEY"] = token
    except ImportError:
        pass
    if not os.getenv("GROQ_API_KEY"):
        raise RuntimeError("Provide GROQ_API_KEY using environment variables or Colab Secrets.")


get_key()
llm = ChatGroq(model=MODEL_NAME, temperature=0)
        
class RouteLabel(BaseModel):
    intent: Literal["inventory", "faq", "other"] = Field(
        description="Choose the appropriate event rental specialist."
    )


class AgentState(TypedDict, total=False):
    message: str
    intent: Literal["inventory", "faq", "other"]
    reply: str
    sources: list[str]


router = llm.with_structured_output(RouteLabel)


def classify(state: AgentState) -> AgentState:
    question = state.get("message", "").strip()
    prompt = (
        "Classify this request into one category only: "
        "inventory = searching available event rental equipment; "
        "faq = event rental policies, setup safety and booking rules; "
        "other = event planning advice and greetings.\n"
        f"Customer: {question}"
    )
    try:
        label = router.invoke(prompt).intent
        return {"intent": label}
    except Exception:
        return {"intent": "other", "reply": "Unable to classify this request. Please rephrase."}


def choose_node(state: AgentState) -> Literal["inventory", "faq", "other"]:
    return state.get("intent", "other")


def read_inventory():
    if not DATA_FILE.exists():
        return []
    with DATA_FILE.open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def detect_rate(text):
    match = re.search(r"(?:under|below|up to|maximum|max)\s*(?:rs\\.?\s*|₹)?\s*(\d{3,6})", text)
    return int(match.group(1)) if match else None


def inventory(state: AgentState) -> AgentState:
    question = state["message"].lower()
    rows = read_inventory()
    if not rows:
        return {"reply": "The equipment inventory file is empty or missing.",
                "sources": ["inventory_template.csv"]}
    limit = detect_rate(question)
    categories = ("projector", "speaker", "microphone", "light", "screen", "camera")
    category = next((item for item in categories if item in question), "")
    requested = re.search(r"\b(\d+)\s+(?:projectors?|speakers?|microphones?|lights?|screens?|cameras?)", question)
    units = int(requested.group(1)) if requested else 1
    matches = []
    for item in rows:
        if str(item.get("status", "")).strip().upper() != "AVAILABLE":
            continue
        try:
            rate = float(item["daily_rate_inr"])
            count = int(item["quantity_available"])
        except (ValueError, TypeError, KeyError):
            continue
        if count < units or (limit is not None and rate > limit):
            continue
        name = f"{item.get('category', '')} {item.get('item_name', '')}"
        if category and category not in name.lower():
            continue
        matches.append(item)
    if not matches:
        return {"reply": "No matching AVAILABLE equipment with enough units is listed.",
                "sources": ["inventory_template.csv"]}
    lines = [
        f"{item.get('item_id')}: {item.get('item_name')} | "
        f"INR {item.get('daily_rate_inr')}/day | "
        f"{item.get('quantity_available')} units | {item.get('location')}"
        for item in matches[:5]
    ]
    prompt = (
        "Summarise only these listed equipment items for the event organiser. "
        "Availability on a specific date requires staff confirmation. "
        "Never invent stock or booking confirmation.\nCustomer: "
        + state["message"] + "\nRows:\n" + "\n".join(lines)
    )
    return {"reply": str(llm.invoke(prompt).content),
            "sources": ["inventory_template.csv"]}


FAQ = (
    "Booking: an enquiry or estimate is not a confirmed reservation. Staff must confirm.\n"
    "Advance notice: request equipment at least 48 hours before an event.\n"
    "Outdoor events: check weather safety, venue permission, power and cable protection.\n"
    "Changes and cancellation: exact rules depend on the signed agreement; ask staff.\n"
    "Equipment checks: test audio and visuals at setup; report problems to staff."
)

def faq(state: AgentState) -> AgentState:
    prompt = (
        "Answer using only the following event FAQ notes. If information is missing, "
        "say rental staff must confirm. Avoid inventing a policy.\n"
        + FAQ + "\nQuestion: " + state["message"]
    )
    return {"reply": str(llm.invoke(prompt).content), "sources": ["FAQ notes in task.py"]}


def general(state: AgentState) -> AgentState:
    if state.get("reply"):
        return {"reply": state["reply"], "sources": []}
    prompt = (
        "You are EventNest AI. Answer general event planning questions clearly in English. "
        "Do not fabricate live rates, equipment stock, or policies.\n"
        "User: " + state["message"]
    )
    return {"reply": str(llm.invoke(prompt).content), "sources": []}


workflow = StateGraph(AgentState)
workflow.add_node("classify", classify)
workflow.add_node("inventory", inventory)
workflow.add_node("faq", faq)
workflow.add_node("other", general)
workflow.add_edge(START, "classify")
workflow.add_conditional_edges(
    "classify", choose_node, {"inventory": "inventory", "faq": "faq", "other": "other"}
)
for node in ("inventory", "faq", "other"):
    workflow.add_edge(node, END)
app = workflow.compile()


def ask(question):
    result = app.invoke({"message": question})
    return result


def main():
    print("EventNest AI: LangGraph specialists (inventory / faq / other).")
    while True:
        text = input("You: ").strip()
        if text.lower() in ("quit", "exit", "bye"):
            break
        if not text:
            continue
        try:
            result = ask(text)
            print("Route:", result.get("intent", "other"))
            print("EventNest AI:", result.get("reply", ""))
            print("Sources:", ", ".join(result.get("sources", [])))
        except Exception as exc:
            print("Request failed:", type(exc).__name__)


if __name__ == "__main__":
    main()
