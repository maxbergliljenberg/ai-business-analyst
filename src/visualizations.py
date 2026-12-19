
import re
import pandas as pd
import plotly.express as px

from pandas.api.types import is_numeric_dtype
from src.query_executor import execute_sql


def normalize_name(column):
    return re.sub(r"[^a-z0-9]", "", column.lower())


def create_chart(df):

    if len(df) < 2 or not df.columns.is_unique:
        return None

    period_names = {
        "year", "calendaryear", "fiscalyear",
        "month", "monthnumberofyear",
        "quarter", "calendarquarter",
        "date", "orderdate", "shipdate",
        "orderdatekey", "shipdatekey",
        "fulldatealternatekey", "yearmonth"
    }

    time_columns = [
        c for c in df.columns
        if normalize_name(c) in period_names
    ]

    numeric_columns = [
        c for c in df.columns
        if is_numeric_dtype(df[c])
        and not normalize_name(c).endswith(("key", "id"))
        and c not in time_columns
    ]

    if not numeric_columns:
        return None

    metric = numeric_columns[0]

    for period in time_columns:

        if not df[period].is_unique:
            continue

        chart_data = df[[period, metric]].copy()

        if "date" in normalize_name(period):

            chart_data[period] = pd.to_datetime(
                chart_data[period].astype(str),
                format="mixed",
                errors="coerce"
            )

        else:

            chart_data[period] = pd.to_numeric(
                chart_data[period],
                errors="coerce"
            )

        if chart_data[period].isna().any():
            continue

        chart_data = chart_data.sort_values(period)

        return px.line(
            chart_data,
            x=period,
            y=metric,
            markers=True,
            title=f"{metric} over time",
            template="plotly_dark"
        )

    category_columns = [
        c for c in df.columns
        if not is_numeric_dtype(df[c])
        and df[c].is_unique
        and not df[c].isna().any()
    ]

    if not category_columns:
        return None

    category = category_columns[0]

    title = f"{metric} by {category}"

    if len(df) > 20:
        title += f" (first 20 of {len(df)} rows)"

    fig = px.bar(
        df.head(20),
        x=metric,
        y=category,
        orientation="h",
        title=title,
        template="plotly_white"
    )

    fig.update_yaxes(autorange="reversed")

    return fig


if __name__ == "__main__":

    query = """
    SELECT
        d.CalendarYear,
        SUM(s.SalesAmount) AS Revenue
    FROM FactInternetSales s
    JOIN DimDate d ON s.OrderDateKey = d.DateKey
    WHERE d.CalendarYear BETWEEN 2011 AND 2013
    GROUP BY d.CalendarYear
    """

    df, truncated = execute_sql(query)

    fig = create_chart(df)

    if fig is not None:
        fig.show()
