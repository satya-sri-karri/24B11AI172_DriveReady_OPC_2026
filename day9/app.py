
import logging
import uuid

from langgraph.types import Command
from langgraph.errors import GraphRecursionError

from team import graph


# -----------------------------------
# 1. LOGGING CONFIGURATION
# -----------------------------------

logging.basicConfig(
    filename="team.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


# -----------------------------------
# 2. DISPLAY RENTAL DETAILS
# -----------------------------------

def display_order(order):
    print("\n========== RENTAL REQUEST ==========")

    print("Customer:", order["customer_name"])
    print("Event Date:", order["event_date"])
    print("Venue:", order["venue"])
    print("Rental Days:", order["days"])

    print("\nEquipment:")

    for item in order["items"]:
        print(
            f"  {item['equipment'].title()} "
            f"x {item['quantity']}"
        )

    print("\nEstimated Total: Rs.", order["total"])
    print("====================================")


# -----------------------------------
# 3. OWNER APPROVAL
# -----------------------------------

def get_owner_decision():
    while True:
        decision = input(
            "\nApprove recording? (yes/no): "
        ).strip().lower()

        if decision in ["yes", "no"]:
            return decision

        print("Please enter only yes or no.")


# -----------------------------------
# 4. MAIN APPLICATION
# -----------------------------------

def main():

    print("\n====================================")
    print("       EVENTNEST AI WORKFORCE")
    print("====================================")

    print("Sales | Marketing | Operations")
    print("Supervisor coordinates all agents.")
    print("Type 'quit' to exit.")

    while True:

        message = input(
            "\nEnter your request: "
        ).strip()

        if message.lower() in ["quit", "exit"]:
            print("\nThank you for using EventNest AI!")
            break

        if not message:
            continue

        # Each request gets its own conversation thread.
        thread_id = str(uuid.uuid4())

        config = {
            "configurable": {
                "thread_id": thread_id
            },
            "recursion_limit": 15
        }

        try:

            logger.info(
                "New request received. Thread: %s",
                thread_id
            )

            # Start the supervisor workflow.
            result = graph.invoke(
                {
                    "message": message,
                    "done": []
                },
                config=config
            )

            # Check whether owner approval is required.
            while "__interrupt__" in result:

                interrupt_data = result["__interrupt__"][0].value

                order = interrupt_data["order"]

                display_order(order)

                decision = get_owner_decision()

                logger.info(
                    "Owner decision: %s | Thread: %s",
                    decision,
                    thread_id
                )

                # Resume the same workflow thread.
                result = graph.invoke(
                    Command(resume=decision),
                    config=config
                )

            # Display final result.
            print("\n========== EVENTNEST RESPONSE ==========")

            if result.get("post"):
                print("\nMARKETING DRAFT:")
                print(result["post"])

            if result.get("invoice"):
                print("\nINVOICE:")
                print(result["invoice"])

            if result.get("reply"):
                print("\n", result["reply"])

            print("========================================")

            logger.info(
                "Request completed. Thread: %s",
                thread_id
            )

        except GraphRecursionError:
            print(
                "\nWorkflow stopped because it exceeded "
                "the allowed number of steps."
            )

            logger.exception("Graph recursion limit reached.")

        except Exception as error:
            print(
                "\nSomething went wrong:",
                type(error).__name__,
                str(error)
            )

            logger.exception("Request failed.")


# -----------------------------------
# 5. APPLICATION ENTRY POINT
# -----------------------------------

if __name__ == "__main__":
    main()
