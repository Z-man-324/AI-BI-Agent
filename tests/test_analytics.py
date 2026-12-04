
import json
import math

import pytest

from analytics_tools import (
    get_sales_summary,
    get_top_countries,
    get_monthly_sales,
    get_filter_options,
)
from agent_tools import (
    sales_summary,
    top_countries,
    monthly_sales,
)


# ============================================================
# AI-Powered Business Intelligence Agent
# Day 9: Analytics and Agent Tool Tests
# ============================================================


def test_overall_net_sales():
    """Verify total net sales against validated baseline."""
    result = get_sales_summary().iloc[0]

    assert math.isclose(
        float(result["net_sales"]),
        9769872.05,
        abs_tol=0.01,
    )


def test_germany_net_sales():
    """Verify Germany sales against known baseline."""
    result = sales_summary(country="Germany")

    assert math.isclose(
        result["net_sales"],
        221698.21,
        abs_tol=0.01,
    )


def test_france_net_sales():
    """Verify France sales against known baseline."""
    result = sales_summary(country="France")

    assert math.isclose(
        result["net_sales"],
        197403.90,
        abs_tol=0.01,
    )


def test_germany_france_difference():
    """Verify cross-market comparison calculation."""
    germany = sales_summary(country="Germany")
    france = sales_summary(country="France")

    difference = (
        germany["net_sales"] - france["net_sales"]
    )

    assert math.isclose(
        difference,
        24294.31,
        abs_tol=0.01,
    )


def test_gross_sales_plus_returns():
    """Net sales must equal gross sales plus returns."""
    result = sales_summary()

    calculated = (
        result["gross_sales"] + result["returns"]
    )

    assert math.isclose(
        calculated,
        result["net_sales"],
        abs_tol=0.01,
    )


def test_sales_orders_and_customers():
    """Verify known order and customer counts."""
    result = sales_summary()

    assert int(result["sales_orders"]) == 19960
    assert int(result["unique_customers"]) == 4338


def test_country_ranking():
    """Verify the top country ranking."""
    result = top_countries(limit=3)["countries"]

    assert len(result) == 3
    assert result[0]["country"] == "United Kingdom"

    sales = [row["net_sales"] for row in result]

    assert sales == sorted(sales, reverse=True)


def test_monthly_sales_json():
    """Monthly results must be valid standard JSON."""
    result = monthly_sales(country="Germany")

    serialized = json.dumps(
        result,
        allow_nan=False,
    )

    assert serialized
    assert len(result["monthly_sales"]) > 0

    assert (
        result["monthly_sales"][0]["mom_growth_pct"]
        is None
    )


def test_date_filter():
    """Verify the December 2010 filtered net sales."""
    from datetime import date

    result = get_sales_summary(
        start_date=date(2010, 12, 1),
        end_date=date(2010, 12, 31),
    ).iloc[0]

    assert math.isclose(
        float(result["net_sales"]),
        748957.02,
        abs_tol=0.01,
    )


def test_country_filter():
    """Country filtering must match the agent tool."""
    filtered = get_sales_summary(
        countries=["Germany"]
    ).iloc[0]

    agent_result = sales_summary(country="Germany")

    assert math.isclose(
        float(filtered["net_sales"]),
        agent_result["net_sales"],
        abs_tol=0.01,
    )


def test_empty_country_filter():
    """An empty country selection must return zero sales."""
    result = get_sales_summary(
        countries=[]
    ).iloc[0]

    assert float(result["net_sales"]) == 0


def test_invalid_country_limit():
    """Reject invalid country ranking limits."""
    with pytest.raises(ValueError):
        get_top_countries(limit=0)

    with pytest.raises(ValueError):
        get_top_countries(limit=100)


def test_filter_options():
    """Verify the available country and date metadata."""
    options = get_filter_options()

    assert "Germany" in options["countries"]
    assert "France" in options["countries"]
    assert options["min_date"] <= options["max_date"]


def test_monthly_sales_order():
    """Monthly records must be sorted chronologically."""
    result = get_monthly_sales()

    months = result["sales_month"].tolist()

    assert months == sorted(months)


def test_nonexistent_country():
    """Unknown countries must not produce invented sales."""
    result = sales_summary(
        country="NonexistentCountryXYZ"
    )

    assert float(result["net_sales"]) == 0
    assert int(result["sales_orders"]) == 0
