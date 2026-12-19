
import json
from prepare_data import prepare_table, data_dir

primary_keys = {
    "FactInternetSales": [
        "SalesOrderNumber", "SalesOrderLineNumber"
    ],
    "DimProduct": ["ProductKey"],
    "DimProductCategory": ["ProductCategoryKey"],
    "DimProductSubcategory": ["ProductSubcategoryKey"],
    "DimCustomer": ["CustomerKey"],
    "DimGeography": ["GeographyKey"],
    "DimSalesTerritory": ["SalesTerritoryKey"],
    "DimDate": ["DateKey"],
    "DimCurrency": ["CurrencyKey"]
}

report = {}

for table, keys in primary_keys.items():

    df = prepare_table(table)

    missing = df.isna().sum()

    report[table] = {
        "rows": len(df),
        "columns": len(df.columns),
        "duplicate_primary_keys": int(
            df.duplicated(subset=keys).sum()
        ),
        "missing_primary_keys": int(
            df[keys].isna().any(axis=1).sum()
        ),
        "missing_values": {
            column: int(count)
            for column, count in missing.items()
            if count > 0
        }
    }

    print(table, report[table])

(data_dir / "quality_report.json").write_text(
    json.dumps(report, indent=4),
    encoding="utf-8"
)

print("Data quality report saved!")
