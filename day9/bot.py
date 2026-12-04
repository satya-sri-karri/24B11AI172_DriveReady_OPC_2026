
import os
import uuid
import logging
import threading

import uvicorn
from dotenv import load_dotenv

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup
)
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters
)

from langgraph.types import Command

from team import graph
from tools import EQUIPMENT, INVENTORY

import web_api
from web_api import app as web_app, booking_status


# -----------------------------------
# CONFIGURATION
# -----------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
OWNER_CHAT_ID = os.getenv("OWNER_CHAT_ID")

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

pending_requests = {}
processed_requests = set()

# Share the same pending requests with the website API.
web_api.pending_requests = pending_requests


# -----------------------------------
# HELPER FUNCTIONS
# -----------------------------------

def money(amount):
    return f"₹{amount:,.0f}"


def main_menu():
    keyboard = [
        [
            InlineKeyboardButton("📦 Rent Equipment", callback_data="menu:rent"),
            InlineKeyboardButton("💰 View Prices", callback_data="menu:prices")
        ],
        [
            InlineKeyboardButton("📊 Availability", callback_data="menu:availability"),
            InlineKeyboardButton("❓ FAQs", callback_data="menu:faq")
        ]
    ]
    return InlineKeyboardMarkup(keyboard)


def cancel_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("❌ Cancel Booking", callback_data="booking:cancel")]
    ])


def get_equipment_name(key):
    return key.replace("_", " ").title()


def get_price(key):
    return EQUIPMENT.get(key, 0)


def get_inventory(key):
    return INVENTORY.get(key, 0)


def format_interrupt(result):
    interrupts = result.get("__interrupt__", [])

    if not interrupts:
        return "Owner approval is pending."

    value = getattr(interrupts[0], "value", None)

    if isinstance(value, dict):
        return value.get("question") or str(value)

    return str(value or "A new rental request needs your approval.")


def format_order(order):
    if not isinstance(order, dict):
        return str(order)

    lines = []

    for item in order.get("items", []):
        if isinstance(item, dict):
            name = item.get("name", item.get("equipment", "Equipment"))
            quantity = item.get("quantity", 0)
            lines.append(f"• {name}: {quantity}")

    return "\n".join(lines) if lines else str(order)


# -----------------------------------
# START AND MAIN MENU
# -----------------------------------

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()

    await update.message.reply_text(
        "👋 Hello! Welcome to EventNest AI.\n\n"
        "I can help you rent event equipment, "
        "check prices and view available quantities.\n\n"
        "Choose an option below:",
        reply_markup=main_menu()
    )


# -----------------------------------
# PRICES AND AVAILABILITY
# -----------------------------------

async def show_prices(query):
    message = "💰 *Equipment Rental Prices*\n\n"

    for key, price in EQUIPMENT.items():
        message += f"• {get_equipment_name(key)}: {money(price)}/day\n"

    message += "\nPrices are calculated per item per day."

    await query.message.reply_text(
        message,
        parse_mode="Markdown",
        reply_markup=main_menu()
    )


async def show_availability(query):
    message = "📊 *Available Equipment Quantities*\n\n"

    for key, quantity in INVENTORY.items():
        message += f"• {get_equipment_name(key)}: {quantity} units\n"

    message += (
        "\nThese are the quantities configured in the current inventory. "
        "Final availability is subject to confirmation."
    )

    await query.message.reply_text(
        message,
        parse_mode="Markdown",
        reply_markup=main_menu()
    )


async def show_faq(query):
    message = (
        "❓ *Frequently Asked Questions*\n\n"
        "*1. How do I rent equipment?*\n"
        "Select Rent Equipment and follow the booking steps.\n\n"
        "*2. How are rental charges calculated?*\n"
        "Price × Quantity × Number of Days.\n\n"
        "*3. Is my booking confirmed immediately?*\n"
        "No. The owner must approve your request first.\n\n"
        "*4. What happens after approval?*\n"
        "The booking is recorded and an invoice is generated.\n"
    )

    await query.message.reply_text(
        message,
        parse_mode="Markdown",
        reply_markup=main_menu()
    )


# -----------------------------------
# BOOKING: EQUIPMENT SELECTION
# -----------------------------------

def equipment_keyboard(booking):
    keyboard = []

    for key in EQUIPMENT:
        selected = key in booking["items"]
        symbol = "✅" if selected else "⬜"

        keyboard.append([
            InlineKeyboardButton(
                f"{symbol} {get_equipment_name(key)}",
                callback_data=f"select:{key}"
            )
        ])

    keyboard.append([
        InlineKeyboardButton("➡️ Continue", callback_data="booking:quantities")
    ])

    keyboard.append([
        InlineKeyboardButton("❌ Cancel", callback_data="booking:cancel")
    ])

    return InlineKeyboardMarkup(keyboard)


async def begin_booking(query, context):
    context.user_data["booking"] = {
        "items": {},
        "step": "equipment"
    }

    await query.message.reply_text(
        "📦 *Select the equipment you need.*\n\n"
        "You can select multiple items.\n"
        "Tap an item to select or deselect it.",
        parse_mode="Markdown",
        reply_markup=equipment_keyboard(context.user_data["booking"])
    )


# -----------------------------------
# BOOKING: QUANTITIES
# -----------------------------------

def quantity_keyboard(booking):
    keyboard = []

    for key, quantity in booking["items"].items():
        keyboard.append([
            InlineKeyboardButton("➖", callback_data=f"qty:minus:{key}"),
            InlineKeyboardButton(
                f"{get_equipment_name(key)}: {quantity}",
                callback_data="noop"
            ),
            InlineKeyboardButton("➕", callback_data=f"qty:plus:{key}")
        ])

    keyboard.append([
        InlineKeyboardButton("➡️ Continue", callback_data="booking:name")
    ])

    keyboard.append([
        InlineKeyboardButton("⬅️ Back", callback_data="booking:equipment"),
        InlineKeyboardButton("❌ Cancel", callback_data="booking:cancel")
    ])

    return InlineKeyboardMarkup(keyboard)


async def show_quantities(query, context):
    booking = context.user_data.get("booking")

    if not booking or not booking["items"]:
        await query.message.reply_text(
            "Please select at least one equipment item first."
        )
        return

    booking["step"] = "quantities"

    await query.message.reply_text(
        "🔢 *Select quantities.*\n\n"
        "Use + and − to change the quantity.",
        parse_mode="Markdown",
        reply_markup=quantity_keyboard(booking)
    )


# -----------------------------------
# BOOKING: CUSTOMER DETAILS
# -----------------------------------

async def ask_name(query, context):
    booking = context.user_data["booking"]
    booking["step"] = "name"

    await query.message.reply_text(
        "👤 Please enter your full name:",
        reply_markup=cancel_keyboard()
    )


async def ask_date(update, context):
    booking = context.user_data["booking"]
    booking["name"] = update.message.text.strip()
    booking["step"] = "date"

    await update.message.reply_text(
        "📅 Enter your event date.\n\n"
        "Example: 20 December 2026",
        reply_markup=cancel_keyboard()
    )


async def ask_venue(update, context):
    booking = context.user_data["booking"]
    booking["date"] = update.message.text.strip()
    booking["step"] = "venue"

    await update.message.reply_text(
        "📍 Enter your event venue:",
        reply_markup=cancel_keyboard()
    )


async def ask_duration(update, context):
    booking = context.user_data["booking"]
    booking["venue"] = update.message.text.strip()
    booking["step"] = "duration"

    keyboard = [
        [
            InlineKeyboardButton("1 Day", callback_data="duration:1"),
            InlineKeyboardButton("2 Days", callback_data="duration:2")
        ],
        [
            InlineKeyboardButton("3 Days", callback_data="duration:3"),
            InlineKeyboardButton("5 Days", callback_data="duration:5")
        ],
        [
            InlineKeyboardButton("7 Days", callback_data="duration:7")
        ],
        [
            InlineKeyboardButton("❌ Cancel", callback_data="booking:cancel")
        ]
    ]

    await update.message.reply_text(
        "⏳ Select the rental duration:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


# -----------------------------------
# BOOKING: PRICE SUMMARY
# -----------------------------------

def calculate_total(booking):
    total = 0
    lines = []

    for key, quantity in booking["items"].items():
        price = get_price(key)
        amount = price * quantity * booking["days"]
        total += amount

        lines.append(
            f"• {get_equipment_name(key)}: "
            f"{quantity} × {money(price)} × {booking['days']} days "
            f"= {money(amount)}"
        )

    return total, lines


async def show_summary(query, context):
    booking = context.user_data["booking"]
    booking["step"] = "confirm"

    total, lines = calculate_total(booking)

    message = (
        "🧾 *Review Your Rental Request*\n\n"
        f"👤 Name: {booking['name']}\n"
        f"📅 Event date: {booking['date']}\n"
        f"📍 Venue: {booking['venue']}\n"
        f"⏳ Duration: {booking['days']} days\n\n"
        "*Equipment and Charges:*\n"
        + "\n".join(lines)
        + f"\n\n💰 *Total: {money(total)}*\n\n"
        "Would you like to submit this request?"
    )

    keyboard = [
        [
            InlineKeyboardButton("✅ Submit Request", callback_data="booking:submit")
        ],
        [
            InlineKeyboardButton("❌ Cancel", callback_data="booking:cancel")
        ]
    ]

    await query.message.reply_text(
        message,
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


# -----------------------------------
# SUBMIT TELEGRAM BOOKING TO LANGGRAPH
# -----------------------------------

async def submit_booking(query, context):
    booking = context.user_data.get("booking")

    if not booking:
        await query.message.reply_text(
            "Your booking session has expired. Please start again."
        )
        return

    for key, quantity in booking["items"].items():
        if quantity > get_inventory(key):
            await query.message.reply_text(
                f"Sorry, only {get_inventory(key)} "
                f"{get_equipment_name(key)} units are configured as available."
            )
            return

    items_text = ", ".join(
        f"{quantity} {get_equipment_name(key)}"
        for key, quantity in booking["items"].items()
    )

    customer_message = (
        f"I want to rent {items_text}. "
        f"My name is {booking['name']}. "
        f"The event date is {booking['date']}. "
        f"The venue is {booking['venue']}. "
        f"I need the equipment for {booking['days']} days."
    )

    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}

    await query.message.reply_text(
        "⏳ Your request is being processed. Please wait..."
    )

    try:
        result = await __import__("asyncio").to_thread(
            graph.invoke,
            {"message": customer_message},
            config
        )

        interrupts = result.get("__interrupt__", [])

        if interrupts:
            pending_requests[thread_id] = {
                "chat_id": query.message.chat_id,
                "config": config,
                "customer_name": booking["name"],
                "source": "telegram"
            }

            owner_message = (
                "🔔 *New Rental Request — Approval Required*\n\n"
                f"👤 Customer: {booking['name']}\n"
                f"📅 Date: {booking['date']}\n"
                f"📍 Venue: {booking['venue']}\n"
                f"⏳ Duration: {booking['days']} days\n\n"
                f"📦 Equipment: {items_text}\n"
                f"💰 Total: {money(calculate_total(booking)[0])}\n\n"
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

            if OWNER_CHAT_ID:
                await context.bot.send_message(
                    chat_id=int(OWNER_CHAT_ID),
                    text=owner_message,
                    parse_mode="Markdown",
                    reply_markup=owner_keyboard
                )

                await query.message.reply_text(
                    "✅ Your request has been sent to the owner for approval.\n\n"
                    "You will receive an update once a decision is made."
                )
            else:
                await query.message.reply_text(
                    "⚠️ Owner approval is not configured. "
                    "Please contact the administrator."
                )

        else:
            await query.message.reply_text(
                str(result.get("reply", "Your request has been processed."))
            )

        context.user_data.clear()

    except Exception:
        logging.exception("Booking submission failed")
        await query.message.reply_text(
            "❌ Something went wrong while processing your request.\n"
            "Please try again using /start."
        )


# -----------------------------------
# OWNER APPROVAL
# -----------------------------------

async def handle_owner_decision(query, context, decision, thread_id):
    if not OWNER_CHAT_ID or str(query.from_user.id) != str(OWNER_CHAT_ID):
        await query.message.reply_text(
            "⛔ You are not authorized to approve this request."
        )
        return

    if thread_id not in pending_requests:
        await query.answer(
            "This request is no longer pending.",
            show_alert=True
        )
        return

    if thread_id in processed_requests:
        await query.answer("This request has already been processed.")
        return

    processed_requests.add(thread_id)
    request = pending_requests[thread_id]

    try:
        result = await __import__("asyncio").to_thread(
            graph.invoke,
            Command(resume=decision),
            request["config"]
        )

        reply = result.get("reply")
        invoice = result.get("invoice")

        if request.get("source") == "website":
            booking_id = request["booking_id"]

            booking_status[booking_id].update({
                "status": "approved" if decision == "yes" else "declined",
                "invoice": invoice or reply,
                "message": (
                    "Your rental request has been approved!"
                    if decision == "yes"
                    else "Unfortunately, your rental request was declined."
                )
            })

        else:
            if decision == "yes":
                customer_message = (
                    "🎉 *Your rental request has been approved!*\n\n"
                    "Your booking has been recorded successfully.\n"
                    "Your invoice has been generated."
                )
            else:
                customer_message = (
                    "❌ Unfortunately, the owner declined your rental request.\n\n"
                    "You can submit another request using /start."
                )

            if invoice:
                customer_message += f"\n\n{invoice}"
            elif reply:
                customer_message += f"\n\n{reply}"

            await context.bot.send_message(
                chat_id=request["chat_id"],
                text=customer_message,
                parse_mode="Markdown"
            )

        await query.edit_message_text(
            f"Request {decision.upper()} — successfully processed."
        )

        del pending_requests[thread_id]

    except Exception:
        logging.exception("Owner decision failed")
        processed_requests.discard(thread_id)

        await query.message.reply_text(
            "Could not process this decision. Please try again."
        )


# -----------------------------------
# CALLBACK HANDLER
# -----------------------------------

async def handle_buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = query.data

    if data.startswith("owner:"):
        _, decision, thread_id = data.split(":", 2)
        await handle_owner_decision(
            query, context, decision, thread_id
        )
        return

    if data == "noop":
        return

    if data.startswith("menu:"):
        option = data.split(":")[1]

        if option == "rent":
            await begin_booking(query, context)
        elif option == "prices":
            await show_prices(query)
        elif option == "availability":
            await show_availability(query)
        elif option == "faq":
            await show_faq(query)

        return

    if data.startswith("select:"):
        key = data.split(":", 1)[1]
        booking = context.user_data.get("booking")

        if not booking or key not in EQUIPMENT:
            return

        if key in booking["items"]:
            del booking["items"][key]
        else:
            booking["items"][key] = 1

        await query.edit_message_reply_markup(
            reply_markup=equipment_keyboard(booking)
        )
        return

    if data.startswith("qty:"):
        _, operation, key = data.split(":", 2)
        booking = context.user_data.get("booking")

        if not booking or key not in booking["items"]:
            return

        current = booking["items"][key]

        if operation == "plus" and current < get_inventory(key):
            booking["items"][key] += 1
        elif operation == "minus":
            booking["items"][key] = max(1, current - 1)

        await query.edit_message_reply_markup(
            reply_markup=quantity_keyboard(booking)
        )
        return

    if data == "booking:quantities":
        await show_quantities(query, context)
        return

    if data == "booking:equipment":
        booking = context.user_data.get("booking")

        if booking:
            await query.message.reply_text(
                "Select your equipment:",
                reply_markup=equipment_keyboard(booking)
            )
        return

    if data == "booking:name":
        await ask_name(query, context)
        return

    if data.startswith("duration:"):
        booking = context.user_data.get("booking")

        if not booking:
            return

        booking["days"] = int(data.split(":")[1])
        await show_summary(query, context)
        return

    if data == "booking:submit":
        await submit_booking(query, context)
        return

    if data == "booking:cancel":
        context.user_data.clear()

        await query.message.reply_text(
            "Your booking process has been cancelled.",
            reply_markup=main_menu()
        )
        return


# -----------------------------------
# CUSTOMER TEXT HANDLER
# -----------------------------------

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    booking = context.user_data.get("booking")

    if not booking:
        await update.message.reply_text(
            "Please choose an option from the menu.",
            reply_markup=main_menu()
        )
        return

    step = booking.get("step")

    if step == "name":
        name = update.message.text.strip()

        if not name:
            await update.message.reply_text("Please enter a valid name.")
            return

        await ask_date(update, context)

    elif step == "date":
        await ask_venue(update, context)

    elif step == "venue":
        await ask_duration(update, context)

    elif step == "duration":
        await update.message.reply_text(
            "Please select the rental duration using the buttons."
        )

    elif step == "confirm":
        await update.message.reply_text(
            "Please use the Submit Request button to continue."
        )

    else:
        await update.message.reply_text(
            "Please use the buttons to complete your booking."
        )


# -----------------------------------
# MAIN
# -----------------------------------

def main():
    if not BOT_TOKEN:
        raise ValueError(
            "TELEGRAM_BOT_TOKEN is missing from day9/.env"
        )

    if not OWNER_CHAT_ID:
        raise ValueError(
            "OWNER_CHAT_ID is missing from day9/.env"
        )

    application = Application.builder().token(BOT_TOKEN).build()

    # Give the API access to the same Telegram bot and owner.
    web_app.state.telegram_bot = application.bot
    web_app.state.owner_chat_id = OWNER_CHAT_ID

    application.add_handler(CommandHandler("start", start))
    application.add_handler(
        CallbackQueryHandler(handle_buttons)
    )
    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text)
    )

    api_thread = threading.Thread(
        target=lambda: uvicorn.run(
            web_app,
            host="127.0.0.1",
            port=8000,
            log_level="info"
        ),
        daemon=True
    )
    api_thread.start()

    print("EventNest AI Telegram bot is running...")
    print("EventNest AI website API is running at http://127.0.0.1:8000")

    application.run_polling()


if __name__ == "__main__":
    main()
