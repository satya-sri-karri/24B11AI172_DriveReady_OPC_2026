
import os
import csv
import json
from pathlib import Path

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.tools import tool

# Load API key from day8/.env
load_dotenv(Path(__file__).resolve().parent / ".env")

# Initialize the Groq model
if not os.getenv("GROQ_API_KEY"):
    raise RuntimeError("GROQ_API_KEY is missing from day9/.env")

llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0
)

# EventNest equipment prices (per day)
EQUIPMENT = {
    "projector": 1200,
    "speaker": 900,
    "microphone": 350
}

# Available equipment quantities
INVENTORY = {
    "projector": 10,
    "speaker": 15,
    "microphone": 20
}

# Frequently asked questions
FAQS = {
    "delivery": "EventNest provides equipment delivery to the event venue.",
    "payment": "Payment details are confirmed during booking.",
    "cancellation": "Contact EventNest support for cancellation requests.",
    "setup": "Setup assistance can be arranged depending on availability.",
    "availability": "Equipment availability must be checked before confirming a booking.",
    "booking": "Share your event date, venue, equipment and quantities to request a booking.",
    "damage": "Customers are responsible for reporting equipment damage immediately.",
    "timing": "Delivery and pickup timings are coordinated with the customer.",
    "location": "EventNest serves selected locations. Contact support to confirm your area.",
    "support": "Contact EventNest support for additional assistance."
}


@tool
def get_price(equipment: str) -> str:
    """Get the daily rental price of projector, speaker or microphone."""
    equipment = equipment.lower().strip()

    if equipment not in EQUIPMENT:
        return "This equipment is not currently listed."

    return f"{equipment} rental costs Rs. {EQUIPMENT[equipment]} per day."


@tool
def check_inventory(equipment: str) -> str:
    """Check the available quantity of an equipment type."""
    equipment = equipment.lower().strip()

    if equipment not in INVENTORY:
        return "This equipment is not currently listed."

    return f"{INVENTORY[equipment]} {equipment}(s) are currently listed in inventory."


@tool
def search_faq(question: str) -> str:
    """Search EventNest frequently asked questions."""
    question = question.lower()

    for keyword, answer in FAQS.items():
        if keyword in question:
            return answer

    return "I could not find an exact answer. Please contact EventNest support."


def save_rental(order: dict) -> None:
    """Save a rental only after owner approval."""
    data_folder = Path(__file__).resolve().parent / "data"
    data_folder.mkdir(exist_ok=True)

    file_path = data_folder / "approved_rentals.csv"

    file_exists = file_path.exists()

    with open(file_path, "a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "request_id",
                "customer_name",
                "items",
                "event_date",
                "venue",
                "days",
                "total"
            ]
        )

        if not file_exists:
            writer.writeheader()

        row = order.copy()
        row["items"] = json.dumps(row.get("items", []))

        writer.writerow(row)
