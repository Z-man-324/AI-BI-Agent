
import duckdb
import pandas as pd

# Step 1: Create sample sales data
sales_data = pd.DataFrame({
    "product": ["Laptop", "Mouse", "Keyboard", "Monitor", "Laptop"],
    "category": ["Electronics", "Accessories", "Accessories",
                 "Electronics", "Electronics"],
    "quantity": [2, 10, 5, 3, 1],
    "unit_price": [1200, 25, 80, 300, 1200]
})

# Step 2: Connect to DuckDB
con = duckdb.connect(database=":memory:")

# Step 3: Register the DataFrame as a SQL table
con.register("sales", sales_data)

# Step 4: Execute a SQL query
result = con.execute("""
    SELECT
        category,
        SUM(quantity * unit_price) AS total_revenue
    FROM sales
    GROUP BY category
    ORDER BY total_revenue DESC
""").df()

# Step 5: Display results
print("Sales Analysis Results:")
print(result)

con.close()
