
import json

import pytest
from google.genai import types

from graph_agent import (
    tool_node,
    route_after_agent,
    MAX_TOOL_ROUNDS,
)


# ============================================================
# AI-Powered Business Intelligence Agent
# Day 9: Offline Agent Workflow Tests
# ============================================================


def make_state(calls, rounds=0, answer=""):
    """Create a simulated LangGraph agent state."""
    return {
        "question": "Test business question",
        "history": [],
        "pending_calls": calls,
        "tool_rounds": rounds,
        "answer": answer,
        "logs": [],
    }


def test_germany_tool_execution():
    state = make_state([
        {
            "name": "sales_summary",
            "args": {"country": "Germany"},
        }
    ])

    result = tool_node(state)

    assert result["tool_rounds"] == 1
    assert len(result["logs"]) == 1

    log = result["logs"][0]

    assert log["tool"] == "sales_summary"
    assert log["arguments"]["country"] == "Germany"
    assert log["result"]["net_sales"] == pytest.approx(
        221698.21, abs=0.01
    )


def test_multiple_tool_calls():
    state = make_state([
        {
            "name": "sales_summary",
            "args": {"country": "Germany"},
        },
        {
            "name": "sales_summary",
            "args": {"country": "France"},
        },
    ])

    result = tool_node(state)

    assert len(result["logs"]) == 2
    assert result["tool_rounds"] == 1

    germany = result["logs"][0]["result"]["net_sales"]
    france = result["logs"][1]["result"]["net_sales"]

    assert germany - france == pytest.approx(
        24294.31, abs=0.01
    )


def test_unknown_tool_rejected():
    state = make_state([
        {
            "name": "delete_database",
            "args": {},
        }
    ])

    result = tool_node(state)

    assert result["logs"][0]["result"]["error"] == (
        "Tool not permitted"
    )


def test_invalid_tool_arguments():
    state = make_state([
        {
            "name": "top_countries",
            "args": {"limit": 100},
        }
    ])

    result = tool_node(state)

    assert result["logs"][0]["result"]["error"] == (
        "Invalid tool arguments"
    )


def test_route_to_tools():
    state = make_state([
        {
            "name": "sales_summary",
            "args": {"country": "Germany"},
        }
    ])

    assert route_after_agent(state) == "tools"


def test_route_to_end():
    state = make_state(
        calls=[],
        answer="Analysis completed.",
    )

    assert route_after_agent(state) == "end"


def test_tool_round_limit():
    state = make_state(
        calls=[
            {
                "name": "sales_summary",
                "args": {"country": "Germany"},
            }
        ],
        rounds=MAX_TOOL_ROUNDS,
    )

    assert route_after_agent(state) == "limit"


def test_tool_response_message_role():
    state = make_state([
        {
            "name": "sales_summary",
            "args": {"country": "Germany"},
        }
    ])

    result = tool_node(state)

    last_message = result["history"][-1]

    assert isinstance(last_message, types.Content)
    assert last_message.role == "user"
    assert last_message.parts[0].function_response is not None


def test_tool_logs_are_json_serializable():
    state = make_state([
        {
            "name": "sales_summary",
            "args": {"country": "Germany"},
        }
    ])

    result = tool_node(state)

    serialized = json.dumps(
        result["logs"],
        allow_nan=False,
    )

    assert serialized
