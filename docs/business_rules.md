
# Business Rules and KPI Definitions

## Data Scope

- Microsoft AdventureWorks Data Warehouse.
- Internet sales only.
- Reporting period: 2010-12-29 to 2014-01-28.
- Each fact table row represents one sales order line.
- USD is assumed to be the common reporting currency.
- No additional currency conversion is applied.

## KPI Definitions

| KPI | SQL expression |
|---|---|
| Revenue | SUM(SalesAmount) |
| Product Cost | SUM(TotalProductCost) |
| Gross Profit | SUM(SalesAmount) - SUM(TotalProductCost) |
| Gross Margin (%) | 100.0 * (SUM(SalesAmount) - SUM(TotalProductCost)) / NULLIF(SUM(SalesAmount), 0) |
| Orders | COUNT(DISTINCT SalesOrderNumber) |
| Customers | COUNT(DISTINCT CustomerKey) |
| Units Sold | SUM(OrderQuantity) |
| Average Order Value | SUM(SalesAmount) / NULLIF(COUNT(DISTINCT SalesOrderNumber), 0) |

## Business Rules

- Use OrderDateKey for sales period analysis.
- Use ShipDateKey for shipment date analysis.
- Calculate gross margin from aggregated revenue and cost.
- Use TotalProductCost for historical profitability analysis.
- Use sales territory for sales market analysis.
- Use customer geography for customer location analysis.
- Account for incomplete calendar years in period comparisons.
- Gross profit is not net profit.
- Do not invent financial information that is unavailable.

## Limitations

Operating expenses, marketing costs and complete financial
statements are not included. Therefore, net profit and
marketing ROI cannot be calculated reliably.
