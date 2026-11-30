# Day 6 — EventNest AI LangGraph Routing

## Objective
Implement a LangGraph workflow that routes event-equipment questions to three specialists.

## Graph
- `classify` uses structured LLM output to choose `inventory`, `faq` or `other`.
- `inventory` reads available equipment from a CSV and filters category, daily price and requested quantity.
- `faq` answers example booking, safety and rental policy questions.
- `other` handles general event planning and greetings.

The graph uses `StateGraph`, `START`, `END`, conditional edges and typed state. It returns an answer with its chosen route and source label.

## Files
- `task.py` — workflow and interactive console
- `inventory_template.csv` — empty equipment inventory template
- `test.csv` — test questions and expected routes
- `README.md` — these instructions

## Setup
Install `langgraph langchain-groq pydantic`. Set `GROQ_API_KEY` as an environment variable or in Colab Secrets. Place both Python and inventory files together and run `python task.py` (or `%run task.py` in Colab).

Inventory columns:
`item_id,category,item_name,daily_rate_inr,quantity_available,location,status,last_verified_at`.

Populate the blank CSV with sample or authorised equipment rows. The graph must not invent rates or bookings when no matching rows exist. FAQ policies are fictional learning examples. Live Groq execution remains unverified.
