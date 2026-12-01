# Day 7 — EventNest AI: VS Code, Hand-offs & Owner Approval

## Objective
Move from Google Colab to a real VS Code project. Build a two-role LangGraph workflow that stops for human approval **before** recording a rental request.

This is an original **event equipment rental** scenario, not the trainer's bakery case study.

## Roles and hand-off
- **Sales & Support:** reads the customer's message, extracts event equipment and date details using Groq, and validates a Pydantic `RentalRequest`.
- **Operations:** records only owner-approved rental requests in `data/approved_rentals.csv`.
- **Hand-off:** `RentalState.request` carries `customer`, `equipment`, `quantity`, `event_date`, `venue`, `days`, `daily_rate_inr`, `estimated_total_inr`, and `request_id`.

**Owner approval:** `owner_approval` calls `interrupt()`. The app resumes the *same* thread with `Command(resume=...)`. A conditional edge sends yes to `operations` and no to `decline`. Nothing is written before approval.

## Structure
```text
day7/
├── app.py
├── graph.py
├── tools.py
├── requirements.txt
├── .env.example
├── .gitignore
├── test_cases.md
└── README.md
```
The program generates `data/approved_rentals.csv` at runtime (excluded from Git).

## Run locally in VS Code (Windows PowerShell)
1. Open the `day7` folder in VS Code.
2. Create a virtual environment:
   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and replace the placeholder with your Groq API key. **Never upload `.env`.**
4. Start:
   ```powershell
   python app.py
   ```

## Try a request
`I'm Maya. I need 2 projectors for 1 day on 12 December at our college auditorium.`

The owner sees an itemised draft. Type `yes` to save exactly one approved request, or `no` to leave the CSV unchanged. For unsupported or incomplete requests, the extraction should fail before the approval step.

## Trainer's 50% checklist
- [x] VS Code-style project files, requirements and ignored secrets
- [x] Two defined roles, validated Pydantic hand-off
- [x] Four nodes: `sales`, `owner_approval`, `operations`, `decline`
- [x] Checkpoint with `InMemorySaver`, `interrupt`, and `Command(resume=...)`
- [x] Safe yes/no test plan and explanation of deliberate duplicate-save failure
- [x] One-line descriptions of Marketing, Sales & Support and Operations for Day 8

## Limitations
Training prices are fictional estimates (projector INR 1200/day, speaker INR 900/day, microphone INR 350/day). Recording an approved enquiry is **not** a booking confirmation. In-memory checkpoints disappear on process restart; production systems should use a persistent checkpointer and idempotent writes. Live Groq calls still require your credentials.
