
import json
import os
from pathlib import Path
from typing import TypedDict

from dotenv import load_dotenv
from google import genai
from google.genai import types, errors
from langgraph.graph import StateGraph, START, END

from agent_tools import (
    sales_summary,
    top_countries,
    monthly_sales,
)

# ============================================================
# AI-Powered Business Intelligence Agent
# Day 6: LangGraph Workflow
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY not found.")

MODEL_NAME = "gemini-3.5-flash-lite"
MAX_TOOL_ROUNDS = 3

SYSTEM_INSTRUCTION = """
You are a business intelligence analytics assistant.

Use the provided tools to answer questions about the
UCI Online Retail dataset.

Rules:
- Always use tools for numerical business questions.
- Never invent business figures.
- Monetary values are in GBP.
- Net sales = gross sales + returns.
- Bad debt adjustments are excluded from net sales.
- Missing customer IDs affect customer counts.
- The dataset covers December 2010 to December 2011.
- The first and last months are incomplete.
- Do not claim causation without evidence.
- If a tool cannot answer a question, explain the limitation.
- Keep answers clear and business-focused.
"""

TOOL_REGISTRY = {
    "sales_summary": sales_summary,
    "top_countries": top_countries,
    "monthly_sales": monthly_sales,
}

client = genai.Client(
    api_key=API_KEY,
    http_options=types.HttpOptions(api_version="v1beta"),
)

CONFIG = types.GenerateContentConfig(
    system_instruction=SYSTEM_INSTRUCTION,
    tools=list(TOOL_REGISTRY.values()),
    automatic_function_calling=(
        types.AutomaticFunctionCallingConfig(disable=True)
    ),
    temperature=0,
)


# ------------------------------------------------------------
# State: shared data between workflow nodes
# ------------------------------------------------------------

class AgentState(TypedDict):
    question: str
    history: list
    pending_calls: list
    tool_rounds: int
    answer: str
    logs: list


# ------------------------------------------------------------
# Node 1: Gemini Agent
# ------------------------------------------------------------

def agent_node(state: AgentState):
    print("\n[Agent Node] Calling Gemini...")

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=state["history"],
        config=CONFIG,
    )

    if not response.candidates:
        return {
            "answer": "No response candidates returned.",
            "pending_calls": [],
        }

    content = response.candidates[0].content

    if content is None:
        return {
            "answer": "Model returned empty content.",
            "pending_calls": [],
        }

    history = state["history"] + [content]

    calls = [
        part.function_call
        for part in (content.parts or [])
        if part.function_call is not None
    ]

    if not calls:
        return {
            "history": history,
            "pending_calls": [],
            "answer": response.text or "No answer returned.",
        }

    pending = [
        {
            "name": call.name,
            "args": dict(call.args or {}),
        }
        for call in calls
    ]

    print("[Agent Node] Tool calls requested:", len(pending))

    return {
        "history": history,
        "pending_calls": pending,
    }


# ------------------------------------------------------------
# Node 2: Execute tools
# ------------------------------------------------------------

def tool_node(state: AgentState):
    print("\n[Tool Node] Executing analytics tools...")

    responses = []
    new_logs = list(state["logs"])

    for call in state["pending_calls"]:
        name = call["name"]
        args = call["args"]

        print("Selected tool:", name)
        print("Arguments:", json.dumps(args))

        if name not in TOOL_REGISTRY:
            result = {"error": "Tool not permitted"}
        else:
            try:
                result = TOOL_REGISTRY[name](**args)
            except (TypeError, ValueError):
                result = {"error": "Invalid tool arguments"}
            except Exception:
                result = {"error": "Tool execution failed"}

        print(
            "Tool result:",
            json.dumps(result, allow_nan=False)[:1000]
        )

        new_logs.append({
            "tool": name,
            "arguments": args,
            "result": result,
        })

        responses.append(
            types.Part.from_function_response(
                name=name,
                response={"result": result},
            )
        )

    # Gemini expects function responses with user role
    new_history = state["history"] + [
        types.Content(
            role="user",
            parts=responses,
        )
    ]

    return {
        "history": new_history,
        "pending_calls": [],
        "tool_rounds": state["tool_rounds"] + 1,
        "logs": new_logs,
    }


# ------------------------------------------------------------
# Conditional routing
# ------------------------------------------------------------

def route_after_agent(state: AgentState):
    if state["answer"]:
        return "end"

    if not state["pending_calls"]:
        return "end"

    if state["tool_rounds"] >= MAX_TOOL_ROUNDS:
        return "limit"

    return "tools"


def limit_node(state: AgentState):
    return {
        "answer": (
            "The agent reached its tool-call limit. "
            "Please try a more specific question."
        )
    }


# ------------------------------------------------------------
# Build LangGraph
# ------------------------------------------------------------

builder = StateGraph(AgentState)

builder.add_node("agent", agent_node)
builder.add_node("tools", tool_node)
builder.add_node("limit", limit_node)

builder.add_edge(START, "agent")

builder.add_conditional_edges(
    "agent",
    route_after_agent,
    {
        "tools": "tools",
        "limit": "limit",
        "end": END,
    },
)

builder.add_edge("tools", "agent")
builder.add_edge("limit", END)

graph = builder.compile()


# ------------------------------------------------------------
# Run the workflow
# ------------------------------------------------------------

def ask_graph_agent(question: str):
    initial_state = {
        "question": question,
        "history": [
            types.Content(
                role="user",
                parts=[
                    types.Part.from_text(text=question)
                ],
            )
        ],
        "pending_calls": [],
        "tool_rounds": 0,
        "answer": "",
        "logs": [],
    }

    return graph.invoke(
        initial_state,
        config={"recursion_limit": 12},
    )


if __name__ == "__main__":
    print("=" * 60)
    print("AI-Powered Business Intelligence Agent")
    print("LangGraph Workflow")
    print("=" * 60)

    print("\nModel:", MODEL_NAME)
    print("Tools:", ", ".join(TOOL_REGISTRY))
    print("\nType 'exit' to quit.")

    try:
        while True:
            question = input("\nYour question: ").strip()

            if question.lower() in {"exit", "quit"}:
                print("Agent stopped.")
                break

            if not question:
                continue

            try:
                result = ask_graph_agent(question)

                print("\n=== AI Answer ===")
                print(result["answer"])

                print("\n=== Workflow Summary ===")
                print("Tool rounds:", result["tool_rounds"])
                print("Tool calls:", len(result["logs"]))

            except errors.APIError as e:
                print("\nGemini API error.")
                print("HTTP status:", e.code)

            except Exception as e:
                print("\nWorkflow error:", type(e).__name__)

    finally:
        client.close()
