from typing import Annotated, TypedDict

from langchain_core.messages import BaseMessage
from langgraph.graph import add_messages


class EmailState(TypedDict):
    instruction: str
    draft_subject: str
    draft_body: str
    decision: str
    edited_body: str
    messages: Annotated[list[BaseMessage], add_messages]
