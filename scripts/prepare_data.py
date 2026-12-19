
import pandas as pd
import csv
import json
from pathlib import Path

project_dir = Path(__file__).resolve().parents[1]
data_dir = project_dir / "data"

schema = json.loads(
    (data_dir / "schema.json").read_text(encoding="utf-8")
)

selected = json.loads(
    (data_dir / "selected_columns.json").read_text(encoding="utf-8")
)


def prepare_table(table):

    df = pd.read_csv(
        data_dir / "raw" / f"{table}.csv",
        sep="|",
        header=None,
        encoding="utf-8-sig",
        quoting=csv.QUOTE_NONE,
        dtype=str,
        keep_default_na=False
    )

    df.columns = [
        column["name"] for column in schema[table]
    ]

    df = df[selected[table]].copy()

    df = df.replace({"": pd.NA, "NULL": pd.NA})

    for column in schema[table]:

        name = column["name"]
        datatype = column["type"]

        if name not in df.columns:
            continue

        if datatype in ["int", "smallint", "tinyint", "bigint"]:
            df[name] = pd.to_numeric(
                df[name], errors="raise"
            ).astype("Int64")

        elif datatype in ["money", "decimal", "float", "numeric"]:
            df[name] = pd.to_numeric(
                df[name], errors="raise"
            ).astype("Float64")

        elif datatype in ["date", "datetime"]:
            df[name] = pd.to_datetime(
                df[name], format="mixed", errors="raise"
            ).dt.strftime("%Y-%m-%d")

    return df


if __name__ == "__main__":

    for table in selected:
        df = prepare_table(table)
        print(f"{table}: {df.shape[0]} rows, "
              f"{df.shape[1]} columns")
