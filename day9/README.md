# Day 9 – EventNest AI

## Overview

EventNest AI is an AI-powered event equipment rental assistant built using Python, LangGraph, Telegram and React.

It simplifies equipment rental bookings through an intelligent workflow that collects customer requirements, calculates rental costs, requests owner approval and generates invoices after approval.

## Problem Statement

Managing event equipment rentals manually can be time-consuming. Customers need to communicate their requirements, while rental owners must verify equipment availability, calculate prices and approve requests.

EventNest AI streamlines this process through an automated, human-in-the-loop booking workflow.

## Features

- Equipment selection and quantity management
- Customer booking details collection
- Rental cost calculation
- Equipment inventory validation
- LangGraph-based multi-agent workflow
- Human-in-the-loop owner approval
- Telegram notifications with Approve and Decline buttons
- Automatic invoice generation after approval
- React-based booking website
- FastAPI backend for website integration
- Automatic booking status updates on the website

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | React, Vite, JavaScript |
| Backend API | FastAPI |
| AI workflow | LangGraph |
| Programming language | Python |
| Messaging interface | Telegram Bot API |
| Data validation | Pydantic |
| Server | Uvicorn |

## Equipment and Pricing

| Equipment | Rental Price |
|---|---:|
| HD Projector | ₹1,200/day |
| Professional Speaker | ₹900/day |
| Wireless Microphone | ₹350/day |

## System Workflow

1. Customer selects equipment through the website or Telegram bot.
2. Customer provides event details and rental duration.
3. The system validates the request and calculates the estimated cost.
4. LangGraph processes the request through the appropriate agents.
5. The owner receives a Telegram notification.
6. The owner approves or declines the request.
7. If approved, the workflow resumes and generates an invoice.
8. The website receives the updated booking status.

## Project Structure

```text
day9/
├── agents.py
├── tools.py
├── team.py
├── bot.py
├── web_api.py
├── data/
├── logs/
└── README.md

frontend/
├── src/
├── public/
├── package.json
└── vite.config.js
```

## Running the Project

### 1. Install Python dependencies

Activate the project's virtual environment and install the dependencies listed in the project's requirements file.

### 2. Configure environment variables

Create the required `.env` file inside the `day9` directory.

Configure the necessary API credentials and Telegram bot settings locally. Never commit secrets to GitHub.

### 3. Start the backend

From the repository root:

```bash
python day9/bot.py
```

The FastAPI server runs at:

```text
http://127.0.0.1:8000
```

### 4. Start the frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the Vite development URL displayed in the terminal.

## Booking API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Check API status |
| POST | `/bookings` | Submit a booking |
| GET | `/bookings/{booking_id}` | Check booking status |

## Human-in-the-Loop Approval

The owner receives booking requests through Telegram and can approve or decline them.

Approved requests continue through the LangGraph workflow and generate an invoice. The website polls the backend to display the updated booking status.

## Testing

The integrated workflow was tested by submitting a website booking, receiving the Telegram owner notification, approving the request and verifying invoice generation.

---

**Project:** EventNest AI  
**Day:** 9 – Agentic AI Workflow and Website Integration
