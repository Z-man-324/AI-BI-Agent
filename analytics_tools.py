
from pathlib import Path
from datetime import date, datetime

import duckdb

# ============================================================
# AI-Powered Business Intelligence Agent
# SQL Analytics Tools - Interactive Filtering
# ============================================================

DB_PATH = (
    Path(__file__).resolve().parent
    / "data"
    / "retail.duckdb"
)


def get_connection():
    """Open the analytics database in read-only mode."""
    if not DB_PATH.exists():
        raise FileNotFoundError(
            "Database not found. Run build_database.py first."
        )
    return duckdb.connect(str(DB_PATH), read_only=True)


def get_filter_options():
    """Get available countries and dataset date boundaries."""
    con = get_connection()
    try:
        countries = con.execute("""
            SELECT DISTINCT country
            FROM retail_transactions
            WHERE country IS NOT NULL
            ORDER BY country
        """).fetchall()

        bounds = con.execute("""
            SELECT
                MIN(CAST(invoice_date AS DATE)),
                MAX(CAST(invoice_date AS DATE))
            FROM retail_transactions
        """).fetchone()

        return {
            "countries": [row[0] for row in countries],
            "min_date": bounds[0],
            "max_date": bounds[1],
        }
    finally:
        con.close()


def build_filters(start_date=None, end_date=None, countries=None):
    """
    Build parameterized SQL filters shared by all tools.
    Returns (where_clause, parameters).
    """
    conditions = ["1 = 1"]
    params = []

    if start_date is not None:
        if not isinstance(start_date, (date, datetime)):
            raise ValueError("start_date must be a date")
        conditions.append("invoice_date >= ?")
        params.append(str(start_date))

    if end_date is not None:
        if not isinstance(end_date, (date, datetime)):
            raise ValueError("end_date must be a date")
        conditions.append(
            "invoice_date < CAST(? AS DATE) + INTERVAL 1 DAY"
        )
        params.append(str(end_date))

    if start_date is not None and end_date is not None:
        if start_date > end_date:
            raise ValueError("Start date cannot exceed end date")

    if countries is not None:
        if not isinstance(countries, (list, tuple)):
            raise ValueError("countries must be a list or tuple")

        if not countries:
            conditions.append("1 = 0")
        else:
            if not all(isinstance(c, str) for c in countries):
                raise ValueError("Country names must be strings")

            placeholders = ", ".join(["?"] * len(countries))
            conditions.append(f"country IN ({placeholders})")
            params.extend(countries)

    return " AND ".join(conditions), params


def get_sales_summary(
    start_date=None,
    end_date=None,
    countries=None,
):
    """Calculate filtered sales KPIs."""
    where_clause, params = build_filters(
        start_date, end_date, countries
    )

    con = get_connection()
    try:
        return con.execute(f"""
            SELECT
                ROUND(COALESCE(SUM(
                    CASE WHEN transaction_type = 'SALE'
                    THEN line_amount ELSE 0 END
                ), 0), 2) AS gross_sales,

                ROUND(COALESCE(SUM(
                    CASE WHEN transaction_type = 'RETURN'
                    THEN line_amount ELSE 0 END
                ), 0), 2) AS returns,

                ROUND(COALESCE(SUM(
                    CASE WHEN transaction_type IN ('SALE', 'RETURN')
                    THEN line_amount ELSE 0 END
                ), 0), 2) AS net_sales,

                COUNT(DISTINCT CASE
                    WHEN transaction_type = 'SALE'
                    THEN invoice_no END
                ) AS sales_orders,

                COUNT(DISTINCT CASE
                    WHEN transaction_type = 'SALE'
                    THEN customer_id END
                ) AS unique_customers

            FROM retail_transactions
            WHERE {where_clause}
        """, params).df()
    finally:
        con.close()


def get_top_countries(
    limit=10,
    start_date=None,
    end_date=None,
    countries=None,
):
    """Rank countries by filtered net sales."""
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise ValueError("limit must be an integer")
    if not 1 <= limit <= 50:
        raise ValueError("limit must be between 1 and 50")

    where_clause, params = build_filters(
        start_date, end_date, countries
    )

    con = get_connection()
    try:
        return con.execute(f"""
            SELECT
                country,
                ROUND(SUM(line_amount), 2) AS net_sales
            FROM retail_transactions
            WHERE {where_clause}
              AND transaction_type IN ('SALE', 'RETURN')
            GROUP BY country
            ORDER BY net_sales DESC, country
            LIMIT ?
        """, [*params, limit]).df()
    finally:
        con.close()


def get_monthly_sales(
    start_date=None,
    end_date=None,
    countries=None,
):
    """Calculate filtered monthly sales and MoM growth."""
    where_clause, params = build_filters(
        start_date, end_date, countries
    )

    con = get_connection()
    try:
        return con.execute(f"""
            WITH monthly AS (
                SELECT
                    DATE_TRUNC('month', invoice_date)
                        AS sales_month,
                    SUM(line_amount) AS net_sales
                FROM retail_transactions
                WHERE {where_clause}
                  AND transaction_type IN ('SALE', 'RETURN')
                  AND invoice_date IS NOT NULL
                GROUP BY 1
            ),
            growth AS (
                SELECT
                    sales_month,
                    net_sales,
                    LAG(net_sales) OVER (
                        ORDER BY sales_month
                    ) AS previous_month_sales
                FROM monthly
            )
            SELECT
                sales_month,
                ROUND(net_sales, 2) AS net_sales,
                ROUND(
                    CASE
                        WHEN previous_month_sales > 0
                        THEN 100.0 *
                            (net_sales - previous_month_sales)
                            / previous_month_sales
                        ELSE NULL
                    END, 2
                ) AS mom_growth_pct
            FROM growth
            ORDER BY sales_month
        """, params).df()
    finally:
        con.close()


if __name__ == "__main__":
    print("\n=== Filter Options ===")
    print(get_filter_options())

    print("\n=== Overall Sales Summary ===")
    print(get_sales_summary().to_string(index=False))

    print("\n=== Top Countries ===")
    print(get_top_countries().to_string(index=False))

    print("\n=== Monthly Sales ===")
    print(get_monthly_sales().to_string(index=False))
