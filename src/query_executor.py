
import sqlite3
import time
import pandas as pd
from contextlib import closing
from src.database import connect_read_only
from src.sql_validator import validate_sql, allowed_tables

MAX_ROWS = 500
TIMEOUT = 5

allowed_functions = {
    "sum", "count", "avg", "min", "max",
    "round", "abs", "coalesce", "nullif",
    "ifnull", "date", "datetime", "strftime",
    "julianday", "lower", "upper", "length",
    "substr", "like", "trim", "replace",
    "row_number", "rank", "dense_rank",
    "lag", "lead"
}



def authorizer(action, arg1, arg2, database, source):

    if action == sqlite3.SQLITE_SELECT:
        return sqlite3.SQLITE_OK

    if action == sqlite3.SQLITE_READ:

        valid_database = (
            database == "main"
            or (database is None and arg2 == "")
        )

        if (
            valid_database
            and (arg1 or "").casefold() in allowed_tables
        ):
            return sqlite3.SQLITE_OK

    if action == sqlite3.SQLITE_FUNCTION:
        if (arg2 or "").casefold() in allowed_functions:
            return sqlite3.SQLITE_OK

    return sqlite3.SQLITE_DENY



def execute_sql(sql):

    validated_sql = validate_sql(sql)

    with closing(connect_read_only()) as connection:

        connection.set_authorizer(authorizer)

        connection.setlimit(
            sqlite3.SQLITE_LIMIT_LENGTH, 2_000_000
        )

        deadline = time.perf_counter() + TIMEOUT

        connection.set_progress_handler(
            lambda: int(time.perf_counter() > deadline),
            1000
        )

        cursor = connection.execute(validated_sql)

        rows = cursor.fetchmany(MAX_ROWS + 1)

        columns = [
            column[0] for column in cursor.description
        ]

        truncated = len(rows) > MAX_ROWS

        df = pd.DataFrame(
            rows[:MAX_ROWS],
            columns=columns
        )

    return df, truncated


if __name__ == "__main__":

    query = """
    SELECT ROUND(
        SUM(SalesAmount) - SUM(TotalProductCost), 2
    ) AS gross_profit
    FROM FactInternetSales
    """

    result, truncated = execute_sql(query)

    print(result.to_string(index=False))
    print(f"Result truncated: {truncated}")
