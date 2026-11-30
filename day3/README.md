# Day 3 — EventNest AI Agent and CSV Evaluation

## Objective
Build a basic event-equipment enquiry agent, test it with a CSV file and maintain a short conversation history.

## Topics
- `create_agent` with Gemini or OpenAI
- Memory using recent user and assistant turns
- Pandas test-case loading
- Simple keyword-group evaluation with PASS, REVIEW and ERROR results
- Preparing drafts for staff review without inventing rental availability

## Run in Colab
1. Install `langchain langchain-google-genai langchain-openai pandas`.
2. Configure `GOOGLE_API_KEY` or `OPENAI_API_KEY` in Colab Secrets.
3. Keep `task.py` and `test.csv` together.
4. Select `PROVIDER` in `task.py`, then execute `%run task.py`.
5. Use `reset` to clear chat memory or `exit` to stop.

The CSV's `expected_groups` use semicolons between required groups and `|` between alternatives. Keyword scores are a rough check, not proof of correct or safe answers. No rental database or messaging integration is connected.
