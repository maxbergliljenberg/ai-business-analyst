
from src.query_executor import execute_sql

query = """
WITH CustomerRevenue AS (
    SELECT
        c.CustomerKey,
        SUM(f.SalesAmount) AS Revenue
    FROM FactInternetSales f
    JOIN DimCustomer c
        ON f.CustomerKey = c.CustomerKey
    WHERE f.OrderDateKey BETWEEN
        (SELECT DateKey FROM DimDate
         WHERE FullDateAlternateKey = '2010-12-29')
        AND
        (SELECT DateKey FROM DimDate
         WHERE FullDateAlternateKey = '2014-01-28')
    GROUP BY c.CustomerKey
),
RankedCustomers AS (
    SELECT
        CustomerKey,
        Revenue,
        ROW_NUMBER() OVER (ORDER BY Revenue DESC) AS rn
    FROM CustomerRevenue
)
SELECT
    100.0 * SUM(CASE WHEN rn <= 10 THEN Revenue END)
    / NULLIF(SUM(Revenue), 0) AS Top10RevenuePct
FROM RankedCustomers;
"""

try:
    df, truncated = execute_sql(query)
    print(df.to_string(index=False))

except Exception as error:
    print(type(error).__name__)
    print(str(error))
