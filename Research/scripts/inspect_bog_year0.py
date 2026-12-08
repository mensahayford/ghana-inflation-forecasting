import pandas as pd

pd.set_option("display.width", 250)
df = pd.read_csv("Data/Raw/BoG_Interest_Rates_monthly.csv", dtype=str)
z = df[df.Year == "0"]
print(z.shape)
print(z.Variable.unique())
print(z.head(30).to_string())
print("values sample:", z.Value.unique()[:20])
