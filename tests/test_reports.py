
import pytest

import report_generator as rg
from agent_tools import sales_summary


# ============================================================
# Day 9: Business Report Validation Tests
# Offline tests - no Gemini API calls
# ============================================================


@pytest.fixture
def sample_report(monkeypatch, tmp_path):
    """Generate a report using a mocked AI response."""

    monkeypatch.setattr(
        rg,
        "REPORT_DIR",
        tmp_path,
    )

    def fake_agent(question):
        return {
            "answer": (
                "Germany generated higher net sales "
                "than France. Further investigation "
                "is needed before identifying causes."
            ),
            "logs": [
                {
                    "tool": "sales_summary",
                    "arguments": {"country": "Germany"},
                }
            ],
        }

    monkeypatch.setattr(
        rg,
        "ask_graph_agent",
        fake_agent,
    )

    return rg.generate_business_report(
        country_a="Germany",
        country_b="France",
    )


def test_report_file_created(sample_report):
    """Report must be saved successfully."""
    from pathlib import Path

    path = Path(sample_report["path"])

    assert path.exists()
    assert path.suffix == ".md"


def test_report_net_sales(sample_report):
    """Report must contain verified net sales."""

    report = sample_report["report"]

    assert "£221,698.21" in report
    assert "£197,403.90" in report


def test_report_difference(sample_report):
    """Difference must match database results."""

    germany = sales_summary("Germany")
    france = sales_summary("France")

    expected = (
        germany["net_sales"]
        - france["net_sales"]
    )

    assert sample_report[
        "net_sales_difference"
    ] == pytest.approx(expected, abs=0.01)

    assert "£24,294.31" in sample_report["report"]


def test_report_leader(sample_report):
    """Higher-sales market must be correct."""

    assert sample_report["leader"] == "Germany"


def test_report_sections(sample_report):
    """Required report sections must exist."""

    report = sample_report["report"]

    required_sections = [
        "Executive KPI Summary",
        "AI-Generated Business Analysis",
        "Monthly Sales Data",
        "Data Quality & Methodology",
    ]

    for section in required_sections:
        assert section in report


def test_report_data_limitations(sample_report):
    """Report must disclose key data limitations."""

    report = sample_report["report"].lower()

    assert "bad debt" in report
    assert "missing customer" in report
    assert "incomplete" in report


def test_report_utf8(sample_report):
    """Saved report must be readable as UTF-8."""
    from pathlib import Path

    path = Path(sample_report["path"])

    saved_text = path.read_text(
        encoding="utf-8"
    )

    assert saved_text == sample_report["report"]
