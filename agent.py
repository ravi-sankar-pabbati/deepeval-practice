"""A small customer support agent built with LangChain's create_agent."""

import sys

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_anthropic import ChatAnthropic
from langchain_core.tools import tool

load_dotenv()

AGENT_MODEL = "claude-haiku-5-5"

SYSTEM_PROMPT = """You are a customer support agent for an online store.
Use the available tools to answer questions about orders and returns."""

# Mock data standing in for a real database
ORDERS = {
    "ORD-1001": {"item": "Wireless Headphones", "category": "electronics",
                 "status": "Shipped", "delivery_date": "December 14, 2026"},
    "ORD-1002": {"item": "Running Shoes", "category": "clothing",
                 "status": "Processing", "delivery_date": "December 18, 2026"},
    "ORD-1003": {"item": "Coffee Maker", "category": "home",
                 "status": "Delivered", "delivery_date": "December 2, 2026"},
}

RETURN_POLICIES = {
    "electronics": "Electronics can be returned within 15 days of delivery, in original packaging.",
    "clothing": "Clothing can be returned within 30 days of delivery, unworn with tags attached.",
    "home": "Home goods can be returned within 30 days of delivery.",
}


@tool
def get_order_status(order_id: str) -> str:
    """Look up an order's item, category, status and delivery date by order ID (e.g. ORD-1001)."""
    order = ORDERS.get(order_id.strip().upper())
    if order is None:
        return f"No order found with ID {order_id}."
    return (f"Order {order_id.upper()}: {order['item']} (category: {order['category']}). "
            f"Status: {order['status']}. Delivery date: {order['delivery_date']}.")


@tool
def get_return_policy(category: str) -> str:
    """Get the return policy for a product category: electronics, clothing, or home."""
    policy = RETURN_POLICIES.get(category.strip().lower())
    if policy is None:
        return f"No return policy found for category '{category}'."
    return policy


agent = create_agent(
    model=ChatAnthropic(model=AGENT_MODEL, max_tokens=2048),
    tools=[get_order_status, get_return_policy],
    system_prompt=SYSTEM_PROMPT,
)


def run_agent(question: str) -> tuple[str, list[dict]]:
    """Run the agent and return (final answer, tool calls it made)."""
    result = agent.invoke({"messages": [{"role": "user", "content": question}]})
    messages = result["messages"]
    tool_calls = [call for m in messages for call in getattr(m, "tool_calls", [])]
    return str(messages[-1].text), tool_calls


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "Where is my order ORD-1001?"
    answer, calls = run_agent(question)
    print(f"Question: {question}")
    print(f"Tools used: {[c['name'] for c in calls]}")
    print(f"Answer: {answer}")
