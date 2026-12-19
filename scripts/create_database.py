
import sqlite3
from prepare_data import (
    prepare_table, data_dir, schema, selected
)

db_path = data_dir / "adventureworks.db"
temp_path = data_dir / "adventureworks_build.db"

temp_path.unlink(missing_ok=True)

primary_keys = {
    "DimCurrency": ["CurrencyKey"],
    "DimDate": ["DateKey"],
    "DimSalesTerritory": ["SalesTerritoryKey"],
    "DimGeography": ["GeographyKey"],
    "DimCustomer": ["CustomerKey"],
    "DimProductCategory": ["ProductCategoryKey"],
    "DimProductSubcategory": ["ProductSubcategoryKey"],
    "DimProduct": ["ProductKey"],
    "FactInternetSales": [
        "SalesOrderNumber", "SalesOrderLineNumber"
    ]
}

foreign_keys = {
    "DimGeography": {
        "SalesTerritoryKey": "DimSalesTerritory"
    },
    "DimCustomer": {
        "GeographyKey": "DimGeography"
    },
    "DimProductSubcategory": {
        "ProductCategoryKey": "DimProductCategory"
    },
    "DimProduct": {
        "ProductSubcategoryKey": "DimProductSubcategory"
    },
    "FactInternetSales": {
        "ProductKey": "DimProduct",
        "CustomerKey": "DimCustomer",
        "OrderDateKey": "DimDate",
        "ShipDateKey": "DimDate",
        "CurrencyKey": "DimCurrency",
        "SalesTerritoryKey": "DimSalesTerritory"
    }
}

type_mapping = {
    "int": "INTEGER",
    "smallint": "INTEGER",
    "tinyint": "INTEGER",
    "bigint": "INTEGER",
    "money": "REAL",
    "decimal": "REAL",
    "float": "REAL",
    "numeric": "REAL"
}

connection = sqlite3.connect(temp_path)

try:
    connection.execute("PRAGMA foreign_keys = ON")

    for table, keys in primary_keys.items():

        df = prepare_table(table)

        types = {
            c["name"]: c["type"]
            for c in schema[table]
        }

        definitions = []

        for column in selected[table]:
            datatype = type_mapping.get(
                types[column], "TEXT"
            )

            required = " NOT NULL" if column in keys else ""

            definitions.append(
                f"{column} {datatype}{required}"
            )

        definitions.append(
            f"PRIMARY KEY ({', '.join(keys)})"
        )

        for fk, parent in foreign_keys.get(table, {}).items():

            parent_key = primary_keys[parent][0]

            definitions.append(
                f"FOREIGN KEY ({fk}) "
                f"REFERENCES {parent}({parent_key})"
            )

        sql = (
            f"CREATE TABLE {table} "
            f"({', '.join(definitions)})"
        )

        connection.execute(sql)

        df.to_sql(
            table,
            connection,
            if_exists="append",
            index=False
        )

        print(f"{table}: {len(df)} rows loaded")

    if connection.execute(
        "PRAGMA foreign_key_check"
    ).fetchall():
        raise ValueError("Invalid foreign keys")

    if connection.execute(
        "PRAGMA integrity_check"
    ).fetchone()[0] != "ok":
        raise ValueError("Database integrity check failed")

    connection.commit()

finally:
    connection.close()

temp_path.replace(db_path)

print("Database created successfully!")
