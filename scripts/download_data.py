
from pathlib import Path
from urllib.request import urlretrieve

base_url = (
    "https://raw.githubusercontent.com/microsoft/"
    "sql-server-samples/master/samples/databases/"
    "adventure-works/data-warehouse-install-script/"
)

project_dir = Path(__file__).resolve().parents[1]
data_dir = project_dir / "data" / "raw"

data_dir.mkdir(parents=True, exist_ok=True)

files = [
    "FactInternetSales.csv",
    "DimProduct.csv",
    "DimProductCategory.csv",
    "DimProductSubcategory.csv",
    "DimCustomer.csv",
    "DimGeography.csv",
    "DimSalesTerritory.csv",
    "DimDate.csv",
    "DimCurrency.csv",
    "instawdbdw.sql"
]

for filename in files:
    print(f"Downloading {filename}...")
    urlretrieve(base_url + filename, data_dir / filename)

print("Download complete!")
