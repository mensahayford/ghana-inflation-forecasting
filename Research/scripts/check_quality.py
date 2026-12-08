import pandas as pd

ir = pd.read_csv("Data/Raw/GSS_InterestRates_StatsBank_1971_2024.csv", encoding="cp1252", na_values=[".."])
ir["date"] = pd.to_datetime(ir.Month, format="%YM%m")
ir = ir.sort_values("date")
print(ir[ir.date < "2003-01-01"][["Month", "Monetary policy rate", "Treasury bill rate (91-day)"]].head(20).to_string())
print("MPR zero/na count:", (ir["Monetary policy rate"] == 0).sum(), ir["Monetary policy rate"].isna().sum())
print("Tbill zero count:", (ir["Treasury bill rate (91-day)"] == 0).sum())
print(ir.tail(12).to_string())

pp = pd.read_csv("Data/Raw/GSS_PPI_StatsBank_2006_2026.csv", encoding="cp1252", na_values=[".."])
pp["date"] = pd.to_datetime(pp.Month, format="%YM%m")
pp = pp.sort_values("date")
col = "Producer Price Index All industries"
pp["chg"] = pp[col].pct_change() * 100
print("\nLargest monthly index changes (possible rebasing):")
print(pp.reindex(pp["chg"].abs().sort_values(ascending=False).index)[["Month", col, "chg"]].head(12).to_string())
