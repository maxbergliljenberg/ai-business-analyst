
import sqlite3
import pandas as pd
from pathlib import Path
from contextlib import closing

data_dir = Path(__file__).resolve().parents[1] / "data"
db_path = data_dir / "adventureworks.db"

query = """
SELECT
    ROUND(SUM(SalesAmount), 2) AS revenue,
    ROUND(SUM(TotalProductCost), 2) AS product_cost,
    ROUND(SUM(SalesAmount) - SUM(TotalProductCost), 2)
        AS gross_profit,
    ROUND(
        100.0 * (SUM(SalesAmount) - SUM(TotalProductCost))
        / NULLIF(SUM(SalesAmount), 0), 2
    ) AS gross_margin,
    COUNT(DISTINCT SalesOrderNumber) AS orders,
    COUNT(DISTINCT CustomerKey) AS customers,
    SUM(OrderQuantity) AS units_sold,
    ROUND(
        SUM(SalesAmount)
        / NULLIF(COUNT(DISTINCT SalesOrderNumber), 0), 2
    ) AS average_order_value
FROM FactInternetSales
"""

with closing(sqlite3.connect(
    db_path.as_uri() + "?mode=ro",
    uri=True
)) as connection:

    df = pd.read_sql_query(query, connection)

print(df.T)

df.to_csv(
    data_dir / "baseline_kpis.csv",
    index=False
)
