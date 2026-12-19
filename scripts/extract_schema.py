
import re
import json
from pathlib import Path

project_dir = Path(__file__).resolve().parents[1]
data_dir = project_dir / "data"

sql_file = data_dir / "raw" / "instawdbdw.sql"
sql_text = sql_file.read_text(encoding="utf-8-sig")

schema = {}

for file in sorted((data_dir / "raw").glob("*.csv")):

    table = file.stem

    pattern = (
        rf"CREATE TABLE \[dbo\]\.\[{table}\]"
        rf"\s*\((.*?)^\)"
    )

    match = re.search(
        pattern, sql_text,
        re.DOTALL | re.MULTILINE | re.IGNORECASE
    )

    if match is None:
        raise ValueError(f"Table not found: {table}")

    columns = re.findall(
        r"^\s*\[([^\]]+)\]\s+\[([^\]]+)\]",
        match.group(1),
        re.MULTILINE
    )

    schema[table] = [
        {"name": name, "type": datatype}
        for name, datatype in columns
    ]

    print(f"{table}: {len(columns)} columns")

output_file = data_dir / "schema.json"

output_file.write_text(
    json.dumps(schema, indent=4),
    encoding="utf-8"
)

print("Schema saved!")
