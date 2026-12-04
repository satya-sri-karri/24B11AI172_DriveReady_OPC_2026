
import asyncio
import uuid
from datetime import date

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from tools import EQUIPMENT, INVENTORY
from team import graph


app = FastAPI(title="EventNest AI API")

# Allow the local React development server to access this API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# The Telegram bot connects its shared dictionary during startup.
pending_requests = {}

# Stores website booking statuses while the application is running.
booking_status = {}


class BookingRequest(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    date: date
    venue: str = Field(min_length=2, max_length=200)
    days: int = Field(ge=1, le=30)
    items: dict[str, int]


@app.get("/")
def home():
    return {
        "message": "EventNest AI API is running",
        "service": "EventNest AI"
    }


@app.post("/bookings")
async def create_booking(booking: BookingRequest):

    if not pending_requests:
        # An empty dictionary is valid after startup, so check the
        # Telegram bot connection separately.
        if not hasattr(app.state, "telegram_bot"):
            raise HTTPException(
                status_code=503,
                detail="Telegram booking service is not connected."
            )

    if not hasattr(app.state, "telegram_bot"):
        raise HTTPException(
            status_code=503,
            detail="Telegram bot is not ready yet."
        )

    if booking.date < date.today():
        raise HTTPException(
            status_code=400,
            detail="Event date cannot be in the past."
        )

    if not booking.items:
        raise HTTPException(
            status_code=400,
            detail="Please select at least one equipment item."
        )

    for item, quantity in booking.items.items():
        if item not in EQUIPMENT:
            raise HTTPException(
                status_code=400,
                detail=f"Unknown equipment: {item}"
            )

        if quantity < 1 or quantity > INVENTORY[item]:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"Invalid quantity for {item}. "
                    f"Available quantity: {INVENTORY[item]}"
                )
            )

    items_text = ", ".join(
        f"{quantity} {item.replace('_', ' ')}"
        for item, quantity in booking.items.items()
    )

    customer_message = (
        f"I want to rent {items_text}. "
        f"My name is {booking.name}. "
        f"The event date is {booking.date.isoformat()}. "
        f"The venue is {booking.venue}. "
        f"I need the equipment for {booking.days} days."
    )

    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}

    try:
        # Run LangGraph without blocking FastAPI's event loop.
        result = await asyncio.to_thread(
            graph.invoke,
            {"message": customer_message},
            config
        )

        if not result.get("__interrupt__"):
            raise HTTPException(
                status_code=422,
                detail=result.get(
                    "reply",
                    "The booking request could not be processed."
                )
            )

        total = sum(
            EQUIPMENT[item] * quantity * booking.days
            for item, quantity in booking.items.items()
        )

        booking_status[thread_id] = {
            "status": "pending",
            "customer_name": booking.name,
            "total": total,
            "invoice": None,
            "message": "Your request is waiting for owner approval."
        }

        pending_requests[thread_id] = {
            "chat_id": None,
            "config": config,
            "customer_name": booking.name,
            "source": "website",
            "booking_id": thread_id
        }

        owner_message = (
            "🔔 *New Website Rental Request — Approval Required*\n\n"
            f"👤 Customer: {booking.name}\n"
            f"📅 Date: {booking.date.isoformat()}\n"
            f"📍 Venue: {booking.venue}\n"
            f"⏳ Duration: {booking.days} days\n\n"
            f"📦 Equipment: {items_text}\n"
            f"💰 Estimated Total: ₹{total:,.0f}\n\n"
            "Please approve or decline this request."
        )

        owner_keyboard = InlineKeyboardMarkup([
            [
                InlineKeyboardButton(
                    "✅ Approve",
                    callback_data=f"owner:yes:{thread_id}"
                ),
                InlineKeyboardButton(
                    "❌ Decline",
                    callback_data=f"owner:no:{thread_id}"
                )
            ]
        ])

        owner_chat_id = app.state.owner_chat_id

        # Notify the owner through the existing Telegram bot.
        await app.state.telegram_bot.send_message(
            chat_id=int(owner_chat_id),
            text=owner_message,
            parse_mode="Markdown",
            reply_markup=owner_keyboard
        )

        return {
            "booking_id": thread_id,
            "status": "pending",
            "message": "Your request has been sent to the owner for approval.",
            "estimated_total": total
        }

    except HTTPException:
        raise

    except Exception as error:
        # Do not expose internal errors or secret configuration.
        print("Website booking error:", str(error))

        if thread_id in pending_requests:
            del pending_requests[thread_id]

        if thread_id in booking_status:
            del booking_status[thread_id]

        raise HTTPException(
            status_code=500,
            detail="Unable to process your booking. Please try again."
        )


@app.get("/bookings/{booking_id}")
def get_booking_status(booking_id: str):

    result = booking_status.get(booking_id)

    if not result:
        raise HTTPException(
            status_code=404,
            detail="Booking not found."
        )

    return result
