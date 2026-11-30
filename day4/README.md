# Day 4 — EventNest AI with Google Sheets

## Objective
Build a Groq-powered event equipment assistant that reads and writes to Google Sheets using LangChain tools.

## Implemented tools
- `search_equipment`: search available items in a Google Sheet by category, city and daily price.
- `rental_estimate`: estimate daily equipment hire for multiple units and days.
- `save_enquiry`: record a customer's event enquiry after explicit consent.

## Sheet structure
**Equipment:** `item_id,category,item_name,daily_rate_inr,quantity_available,location,status,last_verified_at`

**Enquiries:** `enquiry_id,created_at_utc,customer_name,contact,event_date,equipment_requested,location,notes,consent_confirmed`

The workbook is called `EventNest AI - Equipment Rental`. Enter fictional or authorised equipment records into the Equipment tab; it starts with headers only.

## Setup
In Google Colab:
1. Run `%pip install -U langchain langchain-groq gspread google-auth`.
2. Set `GROQ_API_KEY` in Colab Secrets and enable access.
3. Upload `task.py`, then run `%run task.py`.
4. Authorise Google Sheets and add sample equipment rows.
5. Try queries in `test.csv`.

The tool produces estimates, not invoices or confirmed reservations. Never input real customer details without authorisation and explicit consent. Live API calls have not been tested.
