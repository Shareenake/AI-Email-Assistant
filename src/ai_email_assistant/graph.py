from typing import Literal

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph

from .nodes import discard_email, draft_email, human_review, send_email
from .state import EmailState

e_graph_builder = StateGraph(EmailState)

e_graph_builder.add_node("draft_email", draft_email)
e_graph_builder.add_node("send_email", send_email)
e_graph_builder.add_node("discard_email", discard_email)
e_graph_builder.add_node("human_review", human_review)


def route_after_review(state: EmailState) -> Literal["send_email", "discard_email"]:
    if state["decision"] in ("approve", "edit"):
        return "send_email"
    return "discard_email"

e_graph_builder.add_edge(START, "draft_email")
e_graph_builder.add_edge("draft_email", "human_review")
e_graph_builder.add_conditional_edges(
    "human_review",
    route_after_review,
    {"send_email": "send_email", "discard_email": "discard_email"},
)
e_graph_builder.add_edge("send_email", END)
e_graph_builder.add_edge("discard_email", END)

graph = e_graph_builder.compile(checkpointer=MemorySaver())