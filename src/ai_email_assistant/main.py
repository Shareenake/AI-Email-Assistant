from .graph import graph
from langgraph.types import Command


def main() -> None:
    config = {"configurable": {"thread_id": "email-session-001"}}

    initial_state = {
        "instruction": "Write an email to the team announcing our product launch next Friday.",
        "draft_subject": "",
        "draft_body": "",
        "decision": "",
        "edited_body": "",
        "messages": [],
    }

    print("Drafting email...\n")
    graph.invoke(initial_state, config=config)
    snapshot = graph.get_state(config)
    pending = snapshot.next
    review_payload = snapshot.values
    print(f"\nGraph paused at: {pending}")
    print(f"\n{'='*50}")
    print(f"  SUBJECT : {review_payload['draft_subject']}")
    print(f"  BODY    :\n{review_payload['draft_body']}")
    print(f"{'='*50}")

    decision = input("Approve, edit, or discard? ").strip().lower()
    while decision not in {"approve", "edit", "discard"}:
        print("Please enter approve, edit, or discard.")
        decision = input("Decision: ").strip().lower()

    resume_value = {"decision": decision}
    if decision == "edit":
        resume_value["edited_body"] = input("Enter the revised body: ")

    response = graph.invoke(Command(resume=resume_value), config=config)
    print(response["messages"][-1].content)