import pandas as pd

pd.set_option("display.width", 200)

df = pd.read_csv("Data/Raw/GSS_CPI_StatsBank_full_1998_2026.csv", encoding="cp1252", na_values=[".."])
df["date"] = pd.to_datetime(df.Month, format="%YM%m")
df["value"] = pd.to_numeric(df["All sources"], errors="coerce")

cpi = df[(df.Indicator == "Consumer Price Index") & (df.Product == "All products")].set_index("date").value.sort_index()
yoy = df[(df.Indicator == "Year-on-year inflation (%)") & (df.Product == "All products")].set_index("date").value.sort_index()
mom = df[(df.Indicator == "Month-on-month inflation (%)") & (df.Product == "All products")].set_index("date").value.sort_index()

calc_yoy = (cpi / cpi.shift(12) - 1) * 100
calc_mom = (cpi / cpi.shift(1) - 1) * 100

comp = pd.DataFrame({"pub_yoy": yoy, "calc_yoy": calc_yoy.round(1), "pub_mom": mom, "calc_mom": calc_mom.round(1)})
comp["diff_yoy"] = (comp.pub_yoy - comp.calc_yoy).abs()
comp["diff_mom"] = (comp.pub_mom - comp.calc_mom).abs()
print("yoy diff describe:\n", comp.diff_yoy.describe())
print("mom diff describe:\n", comp.diff_mom.describe())
print("\nworst yoy mismatches:")
print(comp.sort_values("diff_yoy", ascending=False).head(10).to_string())
print("\nworst mom mismatches:")
print(comp.sort_values("diff_mom", ascending=False).head(10).to_string())
print("\nCPI index first/last:", cpi.index.min(), cpi.iloc[0], cpi.index.max(), cpi.iloc[-1])
print("months:", len(cpi), "missing:", cpi.isna().sum())
