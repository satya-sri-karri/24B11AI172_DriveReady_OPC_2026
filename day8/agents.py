
import re
from uuid import uuid4

from pydantic import BaseModel, Field
from langgraph.types import interrupt

from tools import (
    llm,
    EQUIPMENT,
    get_price,
    check_inventory,
    search_faq,
    save_rental
)


# -----------------------------------
# 1. STRUCTURED RENTAL REQUEST
# -----------------------------------

class RentalItem(BaseModel):
    equipment: str = Field(
        description="Equipment name: projector, speaker or microphone"
    )
    quantity: int = Field(description="Number of units required")


class RentalRequest(BaseModel):
    customer_name: str = Field(description="Customer's full name")
    items: list[RentalItem] = Field(description="Requested equipment and quantities")
    event_date: str = Field(description="Date of the event")
    venue: str = Field(description="Event venue")
    days: int = Field(description="Number of rental days")


# -----------------------------------
# 2. SALES AND SUPPORT AGENT
# -----------------------------------

def sales(state: dict) -> dict:
    message = state["message"]

    print("\n[Sales Agent] Processing customer request...")

    # Collect relevant information from EventNest tools.
    context = []

    lower_message = message.lower()

    for equipment in EQUIPMENT:
        if equipment in lower_message:
            context.append(get_price.invoke({"equipment": equipment}))
            context.append(check_inventory.invoke({"equipment": equipment}))

    faq_result = search_faq.invoke({"question": message})
    context.append(faq_result)

    # Check whether the customer is requesting a rental.
        # Check whether the customer is requesting a rental.
    rental_phrases = [
        "i want to rent",
        "i need to rent",
        "i would like to rent",
        "looking to rent",
        "book",
        "booking",
        "reserve",
        "reservation",
        "hire"
    ]

    is_rental = any(
        phrase in lower_message for phrase in rental_phrases
    )

    order = None

    if is_rental:
        try:
            extractor = llm.with_structured_output(RentalRequest)

            extracted = extractor.invoke(
                "Extract the rental information from this message. "
                "Do not invent missing information. "
                "Only use projector, speaker or microphone as equipment. "
                "Message: " + message
            )

            items = []

            for item in extracted.items:
                equipment = item.equipment.lower().strip()

                if equipment in EQUIPMENT and item.quantity > 0:
                    items.append({
                        "equipment": equipment,
                        "quantity": item.quantity
                    })

            # Create an order only when all required details are available.
            if (
                extracted.customer_name.strip()
                and items
                and extracted.event_date.strip()
                and extracted.venue.strip()
                and extracted.days > 0
            ):
                total = sum(
                    EQUIPMENT[item["equipment"]] * item["quantity"]
                    * extracted.days
                    for item in items
                )

                order = {
                    "request_id": str(uuid4())[:10].upper(),
                    "customer_name": extracted.customer_name,
                    "items": items,
                    "event_date": extracted.event_date,
                    "venue": extracted.venue,
                    "days": extracted.days,
                    "total": total
                }

        except Exception as error:
            print("[Sales Agent] Could not extract complete rental details.")
            print("Reason:", type(error).__name__)

    # Prepare a customer-friendly response.
    prompt = f"""
    You are the Sales and Support Agent of EventNest,
    an event equipment rental company.

    Customer message:
    {message}

    Information from EventNest tools:
    {context}

    Prepared rental details:
    {order}

    Instructions:
    - Answer politely and clearly.
    - Use the provided prices and information.
    - If rental details are missing, ask the customer for them.
    - Never claim that a booking is confirmed.
    - An owner must approve every rental before it is saved.
    """

    response = llm.invoke(prompt)

    return {
        "reply": response.content,
        "order": order,
        "done": state.get("done", []) + ["sales"]
}



# -----------------------------------
# 3. MARKETING AGENT
# -----------------------------------

def marketing(state: dict) -> dict:
    print("\n[Marketing Agent] Creating promotional content...")

    prompt = f"""
    You are EventNest's Marketing Agent.

    Create an attractive promotional social media post
    based on the following request:

    {state['message']}

    EventNest rents projectors, speakers and microphones.

    Rules:
    - Use friendly and engaging language.
    - Include a suitable headline.
    - Include a clear call to action.
    - Do not invent discounts or special offers.
    - Do not publish the post automatically.
    - Return only a promotional draft.
    """

    response = llm.invoke(prompt)

    return {
    "post": response.content,
    "done": state.get("done", []) + ["marketing"]
}


# -----------------------------------
# 4. OWNER APPROVAL AGENT
# -----------------------------------

def owner_approval(state: dict) -> dict:
    order = state["order"]

    print("\n[Owner Approval] Waiting for owner decision...")

    decision = interrupt({
        "question": "Approve this rental request?",
        "order": order
    })

    approved = str(decision).strip().lower() in ["yes", "y"]

    return {
        "approved": approved
    }


# -----------------------------------
# 5. OPERATIONS AGENT
# -----------------------------------

def operations(state: dict) -> dict:
    print("\n[Operations Agent] Processing approved rental...")

    order = state["order"]

    # Save the rental only after owner approval.
    if not state.get("approved"):
        return {
            "reply": "Rental was not approved. No record was saved.",
            "done": ["operations"]
        }

    save_rental(order)

    invoice = f"""
    =================================
             EVENTNEST INVOICE
    =================================
    Request ID : {order['request_id']}
    Customer   : {order['customer_name']}
    Event Date : {order['event_date']}
    Venue      : {order['venue']}
    Days       : {order['days']}

    Equipment:
"""

    for item in order["items"]:
        equipment = item["equipment"]
        quantity = item["quantity"]
        rate = EQUIPMENT[equipment]

        invoice += (
            f"\n    {equipment.title()} x {quantity}"
            f" @ Rs.{rate}/day"
        )

    invoice += f"""

    ---------------------------------
    Estimated Total: Rs.{order['total']}
    ---------------------------------
    Status: Owner Approved
    =================================
    """

    print(invoice)

    return {
        "invoice": invoice,
        "reply": "Rental approved and saved successfully. Invoice generated.",
        "done": ["operations"]
    }


# -----------------------------------
# 6. DECLINE HANDLER
# -----------------------------------

def decline(state: dict) -> dict:
    print("\n[Operations Agent] Rental request rejected.")

    return {
        "reply": "The owner declined this request. Nothing was recorded.",
        "done": ["decline"]
    }
