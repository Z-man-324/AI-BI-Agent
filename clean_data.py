
import pandas as pd
from pathlib import Path

# ============================================================
# AI-Powered Business Intelligence Agent
# Day 2: Data Cleaning and Transaction Classification
# ============================================================

# Step 1: Define file paths
DATA_DIR = Path("data")
INPUT_FILE = DATA_DIR / "Online Retail.xlsx"
OUTPUT_FILE = DATA_DIR / "retail_cleaned.csv"

# Step 2: Load raw retail data
print("Loading retail dataset...")

df = pd.read_excel(
    INPUT_FILE,
    engine="openpyxl"
)

print(f"Original dataset: {len(df):,} rows")

# Step 3: Preserve raw data
clean_df = df.copy()

# Step 4: Standardize data types
clean_df["InvoiceNo"] = clean_df["InvoiceNo"].astype(str)
clean_df["StockCode"] = clean_df["StockCode"].astype(str)

clean_df["InvoiceDate"] = pd.to_datetime(
    clean_df["InvoiceDate"],
    errors="coerce"
)

# Step 5: Identify cancelled invoices
clean_df["is_cancelled"] = (
    clean_df["InvoiceNo"]
    .str.upper()
    .str.startswith("C")
)

# Step 6: Define transaction classification rules

# Normal sales
sale = (
    (clean_df["Quantity"] > 0)
    & (clean_df["UnitPrice"] > 0)
    & (~clean_df["is_cancelled"])
)

# Returns or cancelled transactions
returned = (
    (clean_df["Quantity"] < 0)
    & (clean_df["UnitPrice"] > 0)
    & (clean_df["is_cancelled"])
)

# Zero-price transactions
zero_price = clean_df["UnitPrice"] == 0

# Bad debt adjustments
bad_debt = (
    clean_df["Description"]
    .fillna("")
    .str.strip()
    .str.lower()
    .eq("adjust bad debt")
    & (clean_df["UnitPrice"] < 0)
)

# Step 7: Assign transaction types
clean_df["transaction_type"] = "REVIEW"

clean_df.loc[sale, "transaction_type"] = "SALE"
clean_df.loc[returned, "transaction_type"] = "RETURN"
clean_df.loc[zero_price, "transaction_type"] = "ZERO_PRICE"

# Apply bad debt classification last
clean_df.loc[
    bad_debt, "transaction_type"
] = "BAD_DEBT_ADJUSTMENT"

# Step 8: Calculate signed transaction amount
clean_df["line_amount"] = (
    clean_df["Quantity"] * clean_df["UnitPrice"]
)

# Step 9: Validate classification
print("\n=== Transaction Types ===")

counts = clean_df["transaction_type"].value_counts()
print(counts)

print("\n=== Revenue by Transaction Type ===")

revenue = (
    clean_df.groupby("transaction_type")["line_amount"]
    .sum()
    .round(2)
)

print(revenue.to_string(float_format=lambda x: f"{x:,.2f}"))

# Step 10: Calculate business KPIs
gross_sales = clean_df.loc[
    clean_df["transaction_type"] == "SALE",
    "line_amount"
].sum()

returns = clean_df.loc[
    clean_df["transaction_type"] == "RETURN",
    "line_amount"
].sum()

net_sales = gross_sales + returns

print("\n=== Business KPIs ===")
print(f"Gross Sales: GBP {gross_sales:,.2f}")
print(f"Returns: GBP {returns:,.2f}")
print(f"Net Sales: GBP {net_sales:,.2f}")

# Step 11: Data quality checks
print("\n=== Data Quality Validation ===")

total_rows = len(clean_df)
classified_rows = counts.sum()
review_rows = counts.get("REVIEW", 0)

print(f"Total rows: {total_rows:,}")
print(f"Classified rows: {classified_rows:,}")
print(f"Unresolved REVIEW rows: {review_rows:,}")

assert total_rows == classified_rows, (
    "ERROR: Transaction row count mismatch!"
)

assert clean_df["transaction_type"].notna().all(), (
    "ERROR: Missing transaction classifications!"
)

assert clean_df.loc[
    clean_df["transaction_type"] == "BAD_DEBT_ADJUSTMENT"
].shape[0] == 2, (
    "ERROR: Expected bad debt adjustments not found!"
)

if review_rows > 0:
    print("WARNING: Some transactions require manual review.")
else:
    print("All transactions classified under current rules.")

# Step 12: Save cleaned data
DATA_DIR.mkdir(parents=True, exist_ok=True)

clean_df.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8"
)

print(f"\nSaved cleaned data to: {OUTPUT_FILE}")
print("\nData cleaning completed successfully!")
