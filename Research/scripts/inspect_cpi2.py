import pandas as pd

p = "Data/Raw/GSS_CPI_StatsBank_full_1998_2026.csv"
df = pd.read_csv(p, encoding="cp1252", na_values=[".."])
df["date"] = pd.to_datetime(df["Month"], format="%YM%m")
df["value"] = pd.to_numeric(df["All sources"], errors="coerce")

for ind in ["Consumer Price Index", "Year-on-year inflation (%)"]:
    print("=====", ind)
    piv = (df[(df.Indicator == ind) & (df.Product.isin(["All products", "Food", "Non-food"]))]
           .pivot_table(index="date", columns="Product", values="value"))
    print(piv.head(6).to_string())
    print("...")
    print(piv.tail(14).to_string())
    print("rows", len(piv), "missing per col", piv.isna().sum().to_dict())

# food minus nonfood correlation check
print("\nFirst dates where Food and Non-food CPI are exactly equal:")
piv = (df[(df.Indicator == "Consumer Price Index") & (df.Product.isin(["Food", "Non-food"]))]
       .pivot_table(index="date", columns="Product", values="value"))
eq = piv[piv["Food"] == piv["Non-food"]]
print(len(eq), eq.index.min() if len(eq) else None, eq.index.max() if len(eq) else None)
print(eq.head(10).to_string())
