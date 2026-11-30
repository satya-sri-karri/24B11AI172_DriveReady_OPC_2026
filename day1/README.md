# Day 1 — EventNest AI Customer Support

## Objective
Create a basic support assistant for a fictional event equipment rental service using Groq and LangChain.

## Topics
- Securely enter a Groq API key using `getpass`
- Initialise `ChatGroq` with a system prompt
- Answer sample requests for projectors, speakers and stage lights
- Demonstrate Prompt Guard with ordinary and suspicious inputs

## Run
Open `task.ipynb` in Google Colab or Jupyter. Run the install cell, enter your own Groq API key when prompted, then run the other cells.

## Example policies
For this learning exercise, equipment enquiries require 48 hours' notice. Availability, prices and bookings always require staff confirmation. Outdoor setups need weather safety checks. These are sample rules, not real company policies.

**File:** `task.ipynb`. The Prompt Guard demonstration is separate from the assistant and does not automatically block messages. Live API calls require your own credentials.
