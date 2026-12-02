
# EventNest AI – Day 8

## Project Overview

EventNest AI is a multi-agent AI workforce designed to manage event equipment rental enquiries, marketing requests and approved bookings.

A supervisor coordinates the agents and assigns tasks based on the incoming request.

## AI Workforce

### 1. Supervisor
- Receives incoming requests.
- Decides which agent should handle the task.
- Coordinates the workflow.
- Tracks completed tasks.

### 2. Sales and Support Agent
- Answers customer enquiries.
- Checks equipment prices.
- Checks listed inventory.
- Searches frequently asked questions.
- Extracts rental request details.

### 3. Marketing Agent
- Creates promotional content.
- Prepares social media drafts.
- Does not publish content automatically.

### 4. Operations Agent
- Processes owner-approved rentals.
- Saves approved rental details.
- Generates invoices.

### 5. Owner Approval
- Reviews rental requests.
- Approves or rejects requests.
- Prevents rejected requests from being saved.

## Workflow

1. Customer or owner submits a request.
2. Supervisor routes the request.
3. Appropriate agent performs the task.
4. Complete rental requests are sent for owner approval.
5. Approved rentals are saved and invoiced.
6. Rejected rentals are not recorded.

## Technology Stack

- Python
- LangChain
- LangGraph
- Groq LLM
- Pydantic
- CSV
- Python logging

## Project Structure

day8/
- app.py
- team.py
- agents.py
- tools.py
- role_cards.md
- requirements.txt
- .env.example
- README.md
- data/
- logs/
- tests/

## Setup

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Create a `.env` file containing:

GROQ_API_KEY=your_actual_api_key

Never upload `.env` or expose your API key.

## Run

```powershell
python app.py
```

## Safety

- Owner approval is required before saving rental records.
- Rejected requests must not be saved.
- Marketing content is only drafted, not published.
- Inventory values are sample training data, not live stock.
- Prices are fictional training prices, not live quotes.

## Logging

Application activity is recorded in `team.log`.

## Testing

Refer to `tests/tests.csv` for the planned test cases.
