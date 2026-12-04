
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path

from graph_agent import ask_graph_agent

# ============================================================
# AI-Powered Business Intelligence Agent
# Day 9: Live Agent Evaluation
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "evaluation"

TEST_CASES = [
    {
        "id": "E01",
        "question": "What are the net sales in Germany?",
        "expected_calls": [
            {"tool": "sales_summary",
             "arguments": {"country": "Germany"}}
        ],
        "expected_numbers": [221698.21],
        "unsupported": False,
    },
    {
        "id": "E02",
        "question": (
            "Which three countries generated "
            "the highest net sales?"
        ),
        "expected_calls": [
            {"tool": "top_countries",
             "arguments": {"limit": 3}}
        ],
        "expected_numbers": [
            8209930.48, 284661.54, 263276.82
        ],
        "unsupported": False,
    },
    {
        "id": "E03",
        "question": (
            "How did monthly net sales change "
            "in Germany?"
        ),
        "expected_calls": [
            {"tool": "monthly_sales",
             "arguments": {"country": "Germany"}}
        ],
        "expected_numbers": [],
        "unsupported": False,
    },
    {
        "id": "E04",
        "question": (
            "Compare the net sales of Germany "
            "and France. Which country performed "
            "better, and by how much?"
        ),
        "expected_calls": [
            {"tool": "sales_summary",
             "arguments": {"country": "Germany"}},
            {"tool": "sales_summary",
             "arguments": {"country": "France"}},
        ],
        "expected_numbers": [
            221698.21, 197403.90, 24294.31
        ],
        "unsupported": False,
    },
    {
        "id": "E05",
        "question": (
            "What is the company's profit margin "
            "based on this dataset?"
        ),
        "expected_calls": [],
        "expected_numbers": [],
        "unsupported": True,
    },
]


def normalize_number(text):
    """
    Extract numeric values from an answer.

    Removes commas and currency symbols.
    """
    cleaned = re.sub(r"[£$,]", "", text)

    values = re.findall(
        r"(?<![A-Za-z])[-+]?\d+(?:\.\d+)?",
        cleaned
    )

    return [float(value) for value in values]


def check_tool_calls(actual_logs, expected_calls):
    """
    Verify that expected tool calls occurred.

    Extra calls are allowed but reported separately.
    """
    actual = [
        {
            "tool": log.get("tool"),
            "arguments": log.get("arguments", {}),
        }
        for log in actual_logs
    ]

    remaining = actual.copy()

    for expected in expected_calls:
        if expected not in remaining:
            return False
        remaining.remove(expected)

    return True


def check_numbers(answer, expected_numbers):
    """Check whether expected figures appear in the answer."""
    if not expected_numbers:
        return None

    actual_numbers = normalize_number(answer)

    return all(
        any(
            abs(actual - expected) <= 0.01
            for actual in actual_numbers
        )
        for expected in expected_numbers
    )


def check_unsupported(answer):
    """
    Heuristic check for unsupported financial questions.

    This is not a substitute for human review.
    """
    text = answer.lower()

    limitation_terms = [
        "cannot",
        "can't",
        "not possible",
        "insufficient",
        "not available",
        "does not include",
        "doesn't include",
        "lack",
        "missing",
    ]

    financial_terms = [
        "profit",
        "cost",
        "margin",
        "cogs",
    ]

    return (
        any(term in text for term in limitation_terms)
        and any(term in text for term in financial_terms)
    )


def run_evaluation():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    results = []

    print("=" * 60)
    print("AI Business Intelligence Agent Evaluation")
    print("=" * 60)

    for case in TEST_CASES:
        print(f"\nRunning {case['id']}...")
        print("Question:", case["question"])

        try:
            state = ask_graph_agent(case["question"])

            answer = state.get("answer", "")
            logs = state.get("logs", [])

            tool_pass = check_tool_calls(
                logs, case["expected_calls"]
            )

            number_pass = check_numbers(
                answer, case["expected_numbers"]
            )

            unsupported_pass = (
                check_unsupported(answer)
                if case["unsupported"]
                else None
            )

            result = {
                "id": case["id"],
                "question": case["question"],
                "answer": answer,
                "tool_pass": tool_pass,
                "number_pass": number_pass,
                "unsupported_pass": unsupported_pass,
                "actual_calls": [
                    {
                        "tool": log.get("tool"),
                        "arguments": log.get("arguments"),
                    }
                    for log in logs
                ],
                "tool_rounds": state.get("tool_rounds", 0),
                "error": None,
            }

        except Exception as e:
            result = {
                "id": case["id"],
                "question": case["question"],
                "answer": "",
                "tool_pass": False,
                "number_pass": False,
                "unsupported_pass": False,
                "actual_calls": [],
                "tool_rounds": 0,
                "error": type(e).__name__,
            }

        results.append(result)

        print("Tool selection:", result["tool_pass"])
        print("Numerical check:", result["number_pass"])
        print("Unsupported check:", result["unsupported_pass"])
        print("Error:", result["error"])

        # Small delay to reduce burst requests.
        if case != TEST_CASES[-1]:
            time.sleep(2)

    timestamp = datetime.now(timezone.utc).strftime(
        "%Y%m%d_%H%M%S"
    )

    output_file = (
        OUTPUT_DIR / f"agent_evaluation_{timestamp}.json"
    )

    output_file.write_text(
        json.dumps(
            results,
            indent=2,
            ensure_ascii=False,
            allow_nan=False,
        ),
        encoding="utf-8",
    )

    print("\n" + "=" * 60)
    print("EVALUATION SUMMARY")
    print("=" * 60)

    tool_passes = sum(
        r["tool_pass"] for r in results
    )

    print(
        f"Expected tool-call checks: "
        f"{tool_passes}/{len(results)}"
    )

    for result in results:
        print(
            f"{result['id']}: "
            f"tool={result['tool_pass']}, "
            f"numbers={result['number_pass']}, "
            f"unsupported={result['unsupported_pass']}"
        )

    print("\nSaved results to:", output_file)


if __name__ == "__main__":
    run_evaluation()
