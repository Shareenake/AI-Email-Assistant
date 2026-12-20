from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langgraph.types import interrupt

from .llm import llm
from .state import EmailState


def draft_email(state: EmailState) -> dict[str, object]:
    system = SystemMessage(
        content=(
            "You are an expert email writer. Given an instruction, write a "
            "professional email in this exact format:\n"
            "SUBJECT: <subject line>\n"
            "BODY:\n"
            "<email body>"
        )
    )
    user = HumanMessage(content=f"Instruction: {state['instruction']}")
    response = llm.invoke([system, user])

    if not isinstance(response.content, str):
        raise TypeError("The email model returned non-text content.")

    subject = ""
    body_lines: list[str] = []
    in_body = False

    for line in response.content.strip().splitlines():
        line = line.strip()
        if line.startswith("SUBJECT:"):
            subject = line.removeprefix("SUBJECT:").strip()
        elif line.startswith("BODY:"):
            in_body = True
        elif in_body:
            body_lines.append(line)

    if not subject or not body_lines:
        raise ValueError("The email model response did not contain a subject and body.")

    return {
        "draft_subject": subject,
        "draft_body": "\n".join(body_lines).strip(),
        "messages": [user, AIMessage(content=response.content)],
    }


def human_review(state: EmailState) -> dict[str, object]:
    """
    Pauses the graph and surfaces the draft to the human.
    The human can respond with:
      - {"decision": "approve"}
      - {"decision": "edit", "edited_body": "...new body text..."}
      - {"decision": "discard"}
    """
    human_input = interrupt(
        {
            "draft_subject": state["draft_subject"],
            "draft_body": state["draft_body"],
            "prompt": "Review this draft. Reply with approve / edit / discard.",
        }
    )

    if not isinstance(human_input, dict):
        raise TypeError("The review response must be a dictionary.")

    decision = human_input.get("decision")
    if decision not in {"approve", "edit", "discard"}:
        raise ValueError("Decision must be approve, edit, or discard.")

    edited_body = human_input.get("edited_body", "")
    if not isinstance(edited_body, str):
        raise TypeError("edited_body must be a string.")

    return {"decision": decision, "edited_body": edited_body}


def send_email(state: EmailState) -> dict[str, object]:
    """Sends the approved (or edited) email."""
    final_body = state["edited_body"] if state["edited_body"] else state["draft_body"]
    print("\nEMAIL SENT")
    print(f"   Subject : {state['draft_subject']}")
    print(f"   Body    :\n{final_body}")
    return {"messages": [AIMessage(content=f"Email sent: {state['draft_subject']}")]}


def discard_email(state: EmailState) -> dict[str, object]:
    """Human chose not to send the email."""
    print("\nEmail discarded by user.")
    return {"messages": [AIMessage(content="Email discarded.")]}
