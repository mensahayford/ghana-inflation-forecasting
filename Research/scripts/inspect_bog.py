import pandas as pd

pd.set_option("display.width", 250)

for f in ["BoG_Exchange_Rates_monthly", "BoG_Interest_Rates_monthly", "BoG_Monetary_Survey_monthly"]:
    df = pd.read_csv(f"Data/Raw/{f}.csv", dtype=str)
    print("=" * 30, f)
    print(df.shape)
    print("years:", sorted(df.Year.unique()))
    print("n variables:", df.Variable.nunique())
    print("dups (Year,Variable):", df.duplicated(subset=["Year", "Variable"]).sum())
    print("empty values:", (df.Value.isna() | (df.Value == "")).sum())
    print("zero values:", (df.Value == "0.00").sum() + (df.Value == "0").sum())
    print(df.head(3).to_string())
