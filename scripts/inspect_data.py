
import pandas as pd
import csv
from pathlib import Path

project_dir = Path(__file__).resolve().parents[1]
data_dir = project_dir / "data" / "raw"

for file in sorted(data_dir.glob("*.csv")):

    df = pd.read_csv(
        file,
        sep="|",
        header=None,
        encoding="utf-8-sig",
        quoting=csv.QUOTE_NONE,
        dtype=str,
        keep_default_na=False
    )

    print(f"{file.name}: {df.shape[0]} rows, "
          f"{df.shape[1]} columns")
