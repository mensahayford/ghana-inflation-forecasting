import pandas as pd

pd.set_option("display.width", 250)
b = pd.read_csv("Data/Raw/BoG_Exchange_Rates_monthly.csv", dtype=str)
b = b[(b.Variable.str.contains("US\\$")) & (b.Year.isin(["2024"]))]
print(b.pivot(index="Month", columns="Variable", values="Value").to_string())

g = pd.read_csv("Data/Raw/GSS_ExchangeRates_StatsBank_1972_2024.csv", encoding="cp1252", na_values=[".."])
print(g.head(8).to_string())
