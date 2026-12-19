
import json
from prepare_data import prepare_table, selected, data_dir

tables = {
    table: prepare_table(table)
    for table in selected
}

relationships = [
    ("FactInternetSales", "ProductKey",
     "DimProduct", "ProductKey"),

    ("FactInternetSales", "CustomerKey",
     "DimCustomer", "CustomerKey"),

    ("FactInternetSales", "OrderDateKey",
     "DimDate", "DateKey"),

    ("FactInternetSales", "ShipDateKey",
     "DimDate", "DateKey"),

    ("FactInternetSales", "CurrencyKey",
     "DimCurrency", "CurrencyKey"),

    ("FactInternetSales", "SalesTerritoryKey",
     "DimSalesTerritory", "SalesTerritoryKey"),

    ("DimProduct", "ProductSubcategoryKey",
     "DimProductSubcategory", "ProductSubcategoryKey"),

    ("DimProductSubcategory", "ProductCategoryKey",
     "DimProductCategory", "ProductCategoryKey"),

    ("DimCustomer", "GeographyKey",
     "DimGeography", "GeographyKey"),

    ("DimGeography", "SalesTerritoryKey",
     "DimSalesTerritory", "SalesTerritoryKey")
]

report = {}

for child, fk, parent, pk in relationships:

    values = tables[child][fk]

    unmatched = values.notna() & ~values.isin(
        tables[parent][pk]
    )

    name = f"{child}.{fk} -> {parent}.{pk}"

    report[name] = {
        "unmatched_keys": int(unmatched.sum()),
        "missing_keys": int(values.isna().sum())
    }

    print(name, report[name])

sold_products = tables["DimProduct"][
    tables["DimProduct"]["ProductKey"].isin(
        tables["FactInternetSales"]["ProductKey"]
    )
]

report["sold_product_missing_values"] = (
    sold_products.isna().sum().to_dict()
)

print(report["sold_product_missing_values"])

(data_dir / "relationship_report.json").write_text(
    json.dumps(report, indent=4),
    encoding="utf-8"
)
