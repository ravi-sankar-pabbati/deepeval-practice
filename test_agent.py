"""DeepEval tests for the support agent. Run with: deepeval test run test_agent.py"""

import pytest
from deepeval import assert_test
from deepeval.metrics import AnswerRelevancyMetric, GEval, ToolCorrectnessMetric
from deepeval.models import AnthropicModel
from deepeval.test_case import LLMTestCase, SingleTurnParams, ToolCall

from agent import run_agent

JUDGE_MODEL = "claude-sonnet-5-5"
judge = AnthropicModel(model=JUDGE_MODEL)

CASES = [
    {
        "id": "order_status",
        "input": "Where is my order ORD-1001?",
        "expected_output": "Order ORD-1001 (Wireless Headphones) has shipped and is due for delivery on December 14, 2026.",
        "expected_tools": ["get_order_status"],
    },
    {
        "id": "return_policy",
        "input": "What is the return policy for electronics?",
        "expected_output": "Electronics can be returned within 15 days of delivery, in the original packaging.",
        "expected_tools": ["get_return_policy"],
    },
    {
        "id": "order_then_policy",
        "input": "Can I still return the item from order ORD-1003? Today is December 10, 2026.",
        "expected_output": "Yes. The Coffee Maker was delivered on December 2, 2026, and home goods can be returned within 30 days of delivery.",
        "expected_tools": ["get_order_status", "get_return_policy"],
    },
    {
        "id": "unknown_order",
        "input": "What's the status of order ORD-9999?",
        "expected_output": "No order was found with ID ORD-9999. The customer should double-check the order ID. No status or delivery details are made up.",
        "expected_tools": ["get_order_status"],
    },
    {
        "id": "missing_order_id",
        "input": "Where is my package?",
        "expected_output": "The agent asks the customer for their order ID, without guessing one.",
        "expected_tools": [],
    },
]


def build_metrics():
    return [
        AnswerRelevancyMetric(threshold=0.7, model=judge),
        GEval(
            name="Correctness",
            criteria=(
                "Check that the actual output agrees with the facts and behavior described in "
                "the expected output. Penalize wrong, missing, or invented information. "
                "Differences in wording or friendly extra phrasing are fine."
            ),
            evaluation_params=[
                SingleTurnParams.INPUT,
                SingleTurnParams.ACTUAL_OUTPUT,
                SingleTurnParams.EXPECTED_OUTPUT,
            ],
            threshold=0.7,
            model=judge,
        ),
        ToolCorrectnessMetric(threshold=1.0, model=judge),
    ]


@pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])
def test_support_agent(case):
    answer, tool_calls = run_agent(case["input"])
    test_case = LLMTestCase(
        name=case["id"],
        input=case["input"],
        actual_output=answer,
        expected_output=case["expected_output"],
        tools_called=[ToolCall(name=c["name"], input_parameters=c["args"]) for c in tool_calls],
        expected_tools=[ToolCall(name=n) for n in case["expected_tools"]],
    )
    assert_test(test_case, build_metrics())
