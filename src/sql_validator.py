
import json
import sqlglot
from sqlglot import exp
from src.database import project_dir

allowed_tables = {
    table.casefold()
    for table in json.loads(
        (project_dir / "data" / "selected_columns.json")
        .read_text(encoding="utf-8")
    )
}


def validate_sql(sql):

    if not isinstance(sql, str) or not sql.strip():
        raise ValueError("Empty or invalid SQL")

    statements = [
        statement
        for statement in sqlglot.parse(sql, read="sqlite")
        if statement is not None
    ]

    if len(statements) != 1:
        raise ValueError("Only one SQL statement is allowed")

    statement = statements[0]

    if not isinstance(statement, (
        exp.Select, exp.Union, exp.Intersect, exp.Except
    )):
        raise ValueError("Only read-only queries are allowed")

    forbidden_nodes = {
        "insert", "update", "delete", "drop",
        "create", "alter", "command", "attach",
        "detach", "pragma", "into", "merge"
    }

    for node in statement.walk():
        if node.key in forbidden_nodes:
            raise ValueError("Forbidden SQL operation")

    cte_names = {
        cte.alias_or_name.casefold()
        for cte in statement.find_all(exp.CTE)
    }

    for table in statement.find_all(exp.Table):

        if table.db or table.catalog:
            raise ValueError("External database access denied")

        if not isinstance(table.this, exp.Identifier):
            raise ValueError("Table function denied")

        if table.name.casefold() not in allowed_tables | cte_names:
            raise ValueError(f"Unknown table: {table.name}")

    forbidden_functions = {
        "load_extension", "readfile",
        "writefile", "eval"
    }

    for function in statement.find_all(exp.Anonymous):
        if function.name.casefold() in forbidden_functions:
            raise ValueError("Forbidden SQL function")

    return sql.strip()


if __name__ == "__main__":

    tests = [
        ("SELECT SUM(SalesAmount) FROM FactInternetSales", True),
        ("SELECT * FROM DimProduct", True),
        ("DELETE FROM DimProduct", False),
        ("DROP TABLE DimCustomer", False),
        ("SELECT * FROM sqlite_master", False),
        ("SELECT 1; DELETE FROM DimProduct", False),
        ("SELECT load_extension('example')", False)
    ]

    passed = 0

    for query, expected in tests:

        try:
            validate_sql(query)
            allowed = True
        except ValueError:
            allowed = False

        correct = allowed == expected

        if correct:
            passed += 1

        print(f"{'PASS' if correct else 'FAIL'}: {query}")

    print(f"Security tests: {passed}/{len(tests)}")
