import pandas as pd

pd.set_option("display.width", 200)

print("=== PPI ===")
pp = pd.read_csv("Data/Raw/GSS_PPI_StatsBank_2006_2026.csv", encoding="cp1252", na_values=[".."])
print(pp.shape)
print(pp.columns.tolist())
print(pp.head(3).to_string())
print(pp.tail(3).to_string())
print("months", pp.Month.iloc[-1], "->", pp.Month.iloc[0], pp.Month.nunique())

print("\n=== Exchange ===")
ex = pd.read_csv("Data/Raw/GSS_ExchangeRates_StatsBank_1972_2024.csv", encoding="cp1252", na_values=[".."])
print(ex.shape, ex.Month.iloc[-1], ex.Month.iloc[0], ex.Month.nunique())
print(ex.head(3).to_string())
print(ex.isna().sum().to_dict())

print("\n=== Interest ===")
ir = pd.read_csv("Data/Raw/GSS_InterestRates_StatsBank_1971_2024.csv", encoding="cp1252", na_values=[".."])
print(ir.shape, ir.Month.iloc[-1], ir.Month.iloc[0], ir.Month.nunique())
print(ir.isna().sum().to_dict())

print("\n=== Monetary ===")
mo = pd.read_csv("Data/Raw/GSS_Monetary_StatsBank_1999_2024.csv", encoding="cp1252", na_values=[".."])
print(mo.shape, mo.Month.iloc[-1], mo.Month.iloc[0], mo.Month.nunique())
print(mo.isna().sum().to_dict())
