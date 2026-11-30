# Day 2 — EventNest AI Equipment Adviser

## Objective
Practice few-shot prompting, structured JSON output, Python functions, decorators, LangChain tools and short conversational memory.

## Demonstrations
1. Classify equipment enquiries as `recommendation`, `comparison`, `setup`, `safety` or `other`.
2. Extract budget, equipment, date and venue details into JSON.
3. Calculate a quantity-based total using a helper function.
4. Demonstrate a logging decorator and an `equipment_guide` tool.
5. Run a chat assistant that retains the last eight exchanges.

## Setup
In Colab run `%pip install -U langchain langchain-groq`. Set `GROQ_API_KEY` under Colab Secrets, enable notebook access, upload `task.py`, and run `%run task.py`.

`equipment_guide` is invoked directly in the demo and is not automatically called by the chat model. The assistant has no live stock, rates or confirmed bookings.
