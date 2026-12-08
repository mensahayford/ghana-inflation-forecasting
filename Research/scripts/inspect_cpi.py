import pandas as pd

p = "Data/Raw/GSS_CPI_StatsBank_full_1998_2026.csv"
df = pd.read_csv(p, encoding="cp1252")
print(df.shape)
print(df.columns.tolist())
print(df.head(8).to_string())
print("---")
print("Indicators:", df.Indicator.unique())
print("Products:", df.Product.unique().tolist())
print("Months:", df.Month.min(), df.Month.max(), df.Month.nunique())
print("--- missing:", df.isna().sum().to_dict())
print("--- dup key:", df.duplicated(subset=["Indicator", "Month", "Product"]).sum())

# Watch out: 'All sources','Local','Import'
sub = df[(df.Product == "All products") & (df.Indicator == "Year-on-year inflation (%)")]
sub = sub.assign(m=pd.to_datetime(sub.Month, format="%YM%m")).sort_values("m")
print(sub[["Month", "All sources", "Local", "Import"]].tail(30).to_string())
