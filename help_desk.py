import os
from typing import Literal

from langchain.chat_models import init_chat_model
from langchain.messages import AIMessage, SystemMessage
from langgraph.graph import END, START, MessagesState, StateGraph
from pydantic import BaseModel, Field

model = init_chat_model(
    os.getenv("FOODIEDESK_MODEL", "groq:openai/gpt-oss-120b"), temperature=0
)


class HelpDeskState(MessagesState):
    intent: str
    order_id: str | None


class Route(BaseModel):
    """How the help desk should handle the customer's latest message."""
    intent: Literal["track_order", "refund", "other"] = Field(
        description="track_order: where is my order or rider; "
                    "refund: refund, late or damaged food; other: the rest")
    order_id: str | None = Field(
        default=None, description="The order id, like FD-2041, if given")


router_model = model.with_structured_output(Route)

ORDERS = {
    "FD-2041": {"status": "Out for delivery", "rider": "Aman", "eta_min": 12},
    "FD-2042": {"status": "Preparing at restaurant", "rider": None, "eta_min": 30},
    "FD-2043": {"status": "Delivered", "rider": "Priya", "eta_min": 0},
}
REFUND_POLICY = """You are FoodieDesk's refund assistant. Policy:
- Food delivered more than 30 minutes late: 50% refund.
- Damaged or wrong items: full refund for those items, photo required.
- Change-of-mind after the restaurant starts cooking: no refund.
Be brief and polite. Ask for the order id if you need it."""
GENERAL_PROMPT = ("You are FoodieDesk's friendly support assistant. Answer briefly. "
                  "For order or refund questions, ask for the order id (like FD-2041).")


def classify(state: HelpDeskState):
    route = router_model.invoke(
        [SystemMessage("You route messages for FoodieDesk's support desk.")]
        + state["messages"])
    if route is None:
        return {"intent": "other", "order_id": None}
    return {"intent": route.intent, "order_id": route.order_id}


def route_by_intent(state: HelpDeskState) -> Literal[
        "track_order", "refund_policy", "general_reply"]:
    if state["intent"] == "track_order":
        return "track_order"
    if state["intent"] == "refund":
        return "refund_policy"
    return "general_reply"


def track_order(state: HelpDeskState):
    order_id = state.get("order_id")
    if not order_id:
        text = "Sure, I can track that. What's your order id (like FD-2041)?"
    elif order_id not in ORDERS:
        text = f"I couldn't find order {order_id}. Please check the id."
    else:
        o = ORDERS[order_id]
        text = f"Order {order_id}: {o['status']}."
        if o["rider"]:
            text += f" Your rider is {o['rider']}."
        if o["eta_min"]:
            text += f" ETA about {o['eta_min']} minutes."
    return {"messages": [AIMessage(text)]}


def refund_policy(state: HelpDeskState):
    return {"messages": [model.invoke(
        [SystemMessage(REFUND_POLICY)] + state["messages"])]}


def general_reply(state: HelpDeskState):
    return {"messages": [model.invoke(
        [SystemMessage(GENERAL_PROMPT)] + state["messages"])]}


builder = StateGraph(HelpDeskState)
builder.add_node("classify", classify)
builder.add_node("track_order", track_order)
builder.add_node("refund_policy", refund_policy)
builder.add_node("general_reply", general_reply)
builder.add_edge(START, "classify")
builder.add_conditional_edges(
    "classify", route_by_intent, ["track_order", "refund_policy", "general_reply"])
builder.add_edge("track_order", END)
builder.add_edge("refund_policy", END)
builder.add_edge("general_reply", END)

graph = builder.compile()