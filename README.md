# Drive Ready OPC 2026 — Agentic AI Assignments

This repository contains my day-wise practical work. I built an original example called **EventNest AI**, an event equipment rental and planning assistant, to demonstrate the Agentic AI concepts covered in training without reusing the trainer's bakery scenario.

| Day | Topic | EventNest AI exercise |
| --- | --- | --- |
| [Day 1](day1/) | Groq API, system prompts, Prompt Guard | Customer support for equipment enquiries |
| [Day 2](day2/) | Few-shot prompts, JSON extraction, decorators, tools, history | Equipment adviser |
| [Day 3](day3/) | LangChain agents, Gemini/OpenAI, CSV evaluation | Event enquiry assistant |
| [Day 4](day4/) | Google Sheets, agent tools, calculations and enquiry capture | Equipment inventory and rental estimator |
| [Day 5](day5/) | PDF RAG, Chroma and thread-specific memory | Event document assistant |
| [Day 6](day6/) | LangGraph StateGraph and conditional routing | Equipment, FAQ and general specialist nodes |
| [Day 7](day7/) | VS Code project, role hand-offs, human approval and checkpoints | Sales prepares a rental request, owner approves or rejects, Operations records approvals |

## Folder structure

```text
day1/ README.md task.ipynb
day2/ README.md task.py
day3/ README.md task.py test.csv
day4/ README.md task.py test.csv
day5/ README.md task.py test.csv
day6/ README.md task.py inventory_template.csv test.csv
day7/ README.md app.py graph.py tools.py requirements.txt .gitignore .env.example test_cases.md
```

Each day includes instructions and requirements. Use only fictional or authorised data and keep API keys in environment variables, Google Colab Secrets or an ignored local .env file. Examples require live testing with your own credentials. Day 7 records approved *requests*, not confirmed reservations.
