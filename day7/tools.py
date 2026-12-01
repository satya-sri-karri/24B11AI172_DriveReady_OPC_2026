"""EventNest AI: approved rental records and equipment rates."""
import csv
from pathlib import Path
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

# Fictional training prices, not live quotes.
EQUIPMENT = {
    "projector": 1200,
    "speaker": 900,
    "microphone": 350,
}
RECORDS_PATH = Path(__file__).resolve().parent / "data" / "approved_rentals.csv"
COLUMNS = ["request_id", "customer", "equipment", "quantity", "event_date",
           "venue", "days", "daily_rate_inr", "estimated_total_inr"]

def get_model():
    """Create the Groq client only when an extraction is requested."""
    import os
    if not os.getenv("GROQ_API_KEY"):
        raise RuntimeError("Add GROQ_API_KEY to day7/.env before running.")
    return ChatGroq(model="openai/gpt-oss-20b", temperature=0)

def save_rental(request: dict, path: Path = RECORDS_PATH) -> None:
    """Append an approved rental request; never run before owner approval."""
    path.parent.mkdir(parents=True, exist_ok=True)
    is_new = not path.exists() or path.stat().st_size == 0
    with path.open("a", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=COLUMNS)
        if is_new:
            writer.writeheader()
        writer.writerow({key: request[key] for key in COLUMNS})
