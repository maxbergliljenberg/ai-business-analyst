
import sqlite3
import pandas as pd
from pathlib import Path
from contextlib import closing

db_path = (
    Path(__file__).resolve().parents[1]
    / "data" / "adventureworks.db"
)

with closing(sqlite3.connect(
    db_path.as_uri() + "?mode=ro",
    uri=True
)) as connection:

    # Dataset overview
    query = """
    SELECT
        COUNT(*) AS order_lines,
        COUNT(DISTINCT SalesOrderNumber) AS orders,
        COUNT(DISTINCT CustomerKey) AS customers,
        MIN(OrderDateKey) AS first_order_date,
        MAX(OrderDateKey) AS last_order_date
    FROM FactInternetSales
    """

    print(pd.read_sql_query(
        query, connection
    ).to_string(index=False))

    # Sales by currency
    query = """
    SELECT
        c.CurrencyAlternateKey AS currency,
        COUNT(*) AS order_lines,
        ROUND(SUM(s.SalesAmount), 2) AS sales_amount,
        ROUND(SUM(s.TotalProductCost), 2) AS product_cost
    FROM FactInternetSales AS s
    JOIN DimCurrency AS c
        ON s.CurrencyKey = c.CurrencyKey
    GROUP BY c.CurrencyAlternateKey
    ORDER BY sales_amount DESC
    """

    print(pd.read_sql_query(
        query, connection
    ).to_string(index=False))

    # Verify currency consistency
    query = """
    WITH sample_product AS (
        SELECT ProductKey
        FROM FactInternetSales
        GROUP BY ProductKey
        ORDER BY COUNT(DISTINCT CurrencyKey) DESC,
                 COUNT(*) DESC
        LIMIT 1
    )
    SELECT
        p.EnglishProductName AS product,
        c.CurrencyAlternateKey AS currency,
        COUNT(*) AS order_lines,
        ROUND(MIN(s.UnitPrice), 2) AS min_price,
        ROUND(MAX(s.UnitPrice), 2) AS max_price,
        p.ListPrice AS list_price
    FROM FactInternetSales AS s
    JOIN DimProduct AS p
        ON s.ProductKey = p.ProductKey
    JOIN DimCurrency AS c
        ON s.CurrencyKey = c.CurrencyKey
    WHERE s.ProductKey IN (
        SELECT ProductKey FROM sample_product
    )
    GROUP BY p.ProductKey, c.CurrencyAlternateKey
    """

    print(pd.read_sql_query(
        query, connection
    ).to_string(index=False))
