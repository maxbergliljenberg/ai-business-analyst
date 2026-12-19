
import pytest
import sqlite3

from contextlib import closing
from sqlglot.errors import SqlglotError
from src.database import connect_read_only
from src.query_executor import execute_sql


def test_gross_profit():

    df, truncated = execute_sql("""
        SELECT SUM(SalesAmount - TotalProductCost)
        FROM FactInternetSales
    """)

    assert df.iloc[0, 0] == pytest.approx(
        12080883.64, rel=0, abs=0.01
    )

    assert not truncated


def test_customer_revenue_regression():

    query = """
    WITH CustomerRevenue AS (
        SELECT c.CustomerKey,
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
        SELECT CustomerKey, Revenue,
               ROW_NUMBER() OVER (
                   ORDER BY Revenue DESC
               ) AS rn
        FROM CustomerRevenue
    )
    SELECT
        100.0 * SUM(CASE WHEN rn <= 10 THEN Revenue END)
        / NULLIF(SUM(Revenue), 0)
    FROM RankedCustomers
    """

    df, truncated = execute_sql(query)

    assert df.iloc[0, 0] == pytest.approx(
        0.449701453535, rel=0, abs=0.000001
    )

    assert not truncated


def test_result_limit():

    df, truncated = execute_sql(
        "SELECT ProductKey FROM DimProduct ORDER BY ProductKey"
    )

    assert len(df) == 500
    assert truncated


def test_read_only_connection():

    with closing(connect_read_only()) as connection:

        with pytest.raises(sqlite3.DatabaseError):

            connection.execute(
                "UPDATE DimProduct "
                "SET ProductKey = ProductKey WHERE 0"
            )


@pytest.mark.parametrize("query", [
    "DELETE FROM DimProduct WHERE 0",
    "DROP TABLE DimProduct",
    "SELECT * FROM sqlite_master",
    "SELECT 1; SELECT 2",
    "SELECT sqlite_version()",
    "ATTACH DATABASE ':memory:' AS other"
])
def test_forbidden_queries(query):

    with pytest.raises((
        ValueError,
        sqlite3.DatabaseError,
        SqlglotError
    )):
        execute_sql(query)
