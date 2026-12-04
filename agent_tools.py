
import json
import math

from analytics_tools import (
    get_sales_summary,
    get_top_countries,
    get_monthly_sales,
)

# ============================================================
# AI-Powered Business Intelligence Agent
# Day 4: Agent Tools with JSON Validation
# ============================================================


def make_json_safe(value):
    """
    Recursively convert values into JSON-safe types.
    Replace NaN and Infinity with None.
    """
    if isinstance(value, dict):
        return {
            str(k): make_json_safe(v)
            for k, v in value.items()
        }

    if isinstance(value, (list, tuple)):
        return [make_json_safe(v) for v in value]

    if value is None:
        return None

    if hasattr(value, "item"):
        value = value.item()

    if isinstance(value, float):
        if not math.isfinite(value):
            return None

    if hasattr(value, "isoformat"):
        return value.isoformat()

    return value


def sales_summary(country: str = "") -> dict:
    """
    Get sales KPIs for one country or all countries.

    Args:
        country: Optional country name.
                 Empty string means all countries.
    """
    countries = [country] if country else None

    result = get_sales_summary(countries=countries)

    return make_json_safe(result.iloc[0].to_dict())


def top_countries(limit: int = 10) -> dict:
    """
    Rank countries by net sales.

    Args:
        limit: Number of countries to return (1-50).
    """
    result = get_top_countries(limit=limit)

    return make_json_safe({
        "countries": result.to_dict(orient="records")
    })


def monthly_sales(country: str = "") -> dict:
    """
    Get monthly net sales and month-over-month growth.

    Args:
        country: Optional country name.
                 Empty string means all countries.
    """
    countries = [country] if country else None

    result = get_monthly_sales(countries=countries)

    result["sales_month"] = (
        result["sales_month"].dt.strftime("%Y-%m-%d")
    )

    return make_json_safe({
        "monthly_sales": result.to_dict(orient="records")
    })


if __name__ == "__main__":

    print("\n=== Agent Tool JSON Validation ===")

    germany = sales_summary(country="Germany")
    print("\nGermany Sales Summary:")
    print(json.dumps(germany, indent=2, allow_nan=False))

    countries = top_countries(limit=3)
    print("\nTop 3 Countries:")
    print(json.dumps(countries, indent=2, allow_nan=False))

    monthly = monthly_sales(country="Germany")
    print("\nGermany Monthly Sales:")
    print(json.dumps(monthly, indent=2, allow_nan=False))

    print("\nAll agent tools returned valid JSON!")
