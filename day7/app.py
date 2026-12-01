"""Run with: python app.py. Owner approval is entered locally in the terminal."""
from uuid import uuid4
from langgraph.types import Command
from graph import graph


def process_request(message: str, owner_decision: str):
    """Submit and resume the SAME thread. Useful for automated tests too."""
    config = {"configurable": {"thread_id": str(uuid4())}}
    result = graph.invoke({"message": message}, config)
    if "__interrupt__" not in result:
        raise RuntimeError("The approval checkpoint was not reached.")
    details = result["__interrupt__"][0].value
    print("Draft for owner:", details["request"])
    if owner_decision.strip().lower() not in {"yes", "no"}:
        raise ValueError("Owner must enter yes or no.")
    return graph.invoke(Command(resume=owner_decision), config)


def main():
    print("EventNest AI — Day 7 owner approval demo")
    print("Enter a request with name, equipment, quantity, date, venue and rental days.")
    while True:
        message = input("\nCustomer (or 'quit'): ").strip()
        if message.lower() in {"quit", "exit"}:
            break
        if not message:
            continue
        config = {"configurable": {"thread_id": str(uuid4())}}
        try:
            result = graph.invoke({"message": message}, config)
            if "__interrupt__" not in result:
                print(result.get("reply", "No approval was requested."))
                continue
            details = result["__interrupt__"][0].value
            print("\nOWNER REVIEW")
            for key, value in details["request"].items():
                print(f"  {key}: {value}")
            decision = input("Approve recording? (yes/no): ").strip().lower()
            while decision not in {"yes", "no"}:
                decision = input("Please enter exactly yes or no: ").strip().lower()
            result = graph.invoke(Command(resume=decision), config)
            print("EventNest AI:", result["reply"])
        except Exception as exc:
            print("Could not process request:", type(exc).__name__, str(exc))
            print("Please provide complete supported equipment and event details.")


if __name__ == "__main__":
    main()
