
from pathlib import Path

import duckdb
import pandas as pd

# ============================================================
# AI-Powered Business Intelligence Agent
# Day 2: Build Persistent DuckDB Database
# ============================================================

DATA_DIR = Path("data")
CSV_FILE = DATA_DIR / "retail_cleaned.csv"
DB_FILE = DATA_DIR / "retail.duckdb"

EXPECTED_ROWS = 541909

# Step 1: Check input file
if not CSV_FILE.exists():
    raise FileNotFoundError(
        "Cleaned data not found. Run clean_data.py first."
    )

print("Loading cleaned retail data...")

df = pd.read_csv(
    CSV_FILE,
    dtype={
        "InvoiceNo": "string",
        "StockCode": "string",
        "Description": "string",
        "Country": "string"
    },
    parse_dates=["InvoiceDate"],
    low_memory=False
)

print(f"Loaded {len(df):,} rows")

# Step 2: Validate source data
assert len(df) == EXPECTED_ROWS, (
    f"Unexpected row count: {len(df)}"
)

assert df["transaction_type"].notna().all(), (
    "Missing transaction classifications"
)

# Step 3: Create persistent database
print("\nCreating DuckDB database...")

con = duckdb.connect(str(DB_FILE))

try:
    # Step 4: Import cleaned data
    con.register("source_df", df)

    con.execute("""
        CREATE OR REPLACE TABLE retail_transactions AS
        SELECT
            CAST(InvoiceNo AS VARCHAR) AS invoice_no,
            CAST(StockCode AS VARCHAR) AS stock_code,
            CAST(Description AS VARCHAR) AS description,
            CAST(Quantity AS INTEGER) AS quantity,
            CAST(InvoiceDate AS TIMESTAMP) AS invoice_date,
            CAST(UnitPrice AS DOUBLE) AS unit_price,
            CAST(CustomerID AS VARCHAR) AS customer_id,
            CAST(Country AS VARCHAR) AS country,
            CAST(is_cancelled AS BOOLEAN) AS is_cancelled,
            CAST(transaction_type AS VARCHAR)
                AS transaction_type,
            CAST(line_amount AS DOUBLE) AS line_amount
        FROM source_df
    """)

    # Step 5: Validate database row count
    row_count = con.execute("""
        SELECT COUNT(*)
        FROM retail_transactions
    """).fetchone()[0]

    assert row_count == EXPECTED_ROWS, (
        "Database row count mismatch!"
    )

    # Step 6: Verify transaction classification
    print("\n=== Transaction Types ===")

    result = con.execute("""
        SELECT
            transaction_type,
            COUNT(*) AS row_count,
            ROUND(SUM(line_amount), 2) AS total_amount
        FROM retail_transactions
        GROUP BY transaction_type
        ORDER BY transaction_type
    """).df()

    print(result.to_string(index=False))

    # Step 7: Calculate business KPIs
    print("\n=== Business KPIs ===")

    kpis = con.execute("""
        SELECT
            ROUND(
                SUM(CASE
                    WHEN transaction_type = 'SALE'
                    THEN line_amount ELSE 0 END), 2
            ) AS gross_sales,

            ROUND(
                SUM(CASE
                    WHEN transaction_type = 'RETURN'
                    THEN line_amount ELSE 0 END), 2
            ) AS returns,

            ROUND(
                SUM(CASE
                    WHEN transaction_type IN ('SALE', 'RETURN')
                    THEN line_amount ELSE 0 END), 2
            ) AS net_sales

        FROM retail_transactions
    """).df()

    print(kpis.to_string(index=False))

    # Step 8: Validate known business results
    net_sales = float(kpis.loc[0, "net_sales"])

    assert abs(net_sales - 9769872.05) < 0.01, (
        "Net sales does not match cleaned data!"
    )

    print("\nDatabase validation passed!")

finally:
    con.close()

print(f"\nDatabase saved to: {DB_FILE}")
print("Database build completed successfully!")
