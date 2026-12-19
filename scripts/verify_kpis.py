
import pandas as pd
import math
from prepare_data import prepare_table, data_dir

df = prepare_table("FactInternetSales")

revenue = df["SalesAmount"].sum()
cost = df["TotalProductCost"].sum()
orders = df["SalesOrderNumber"].nunique()

pandas_results = {
    "revenue": revenue,
    "product_cost": cost,
    "gross_profit": revenue - cost,
    "gross_margin": 100 * (revenue - cost) / revenue,
    "orders": orders,
    "customers": df["CustomerKey"].nunique(),
    "units_sold": df["OrderQuantity"].sum(),
    "average_order_value": revenue / orders
}

sql_results = pd.read_csv(
    data_dir / "baseline_kpis.csv"
).iloc[0]

matches = 0

for name, value in pandas_results.items():

    tolerance = (
        0 if name in ["orders", "customers", "units_sold"]
        else 0.01
    )

    correct = math.isclose(
        float(value),
        float(sql_results[name]),
        rel_tol=0,
        abs_tol=tolerance
    )

    if correct:
        matches += 1

    print(f"{name}: {'PASS' if correct else 'FAIL'}")

print(f"Verified KPIs: {matches}/{len(pandas_results)}")
