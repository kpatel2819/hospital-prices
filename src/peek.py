import pandas as pd

prices = pd.read_parquet("data/clean/prices.parquet")
codes = pd.read_csv("transform/seeds/procedures.csv", dtype=str)["code"]
pied = prices[
    (prices["hospital"] == "Piedmont")
    & prices["code"].isin(codes)
    & prices["price"].notna()
]

print(pied.groupby(["billing_class", "setting"]).size().to_string())
print(pied.groupby(["payer", "plan", "method"]).size().to_string())

big = pied["payer"].str.contains("AETNA|CIGNA|UNITED|UHC|ANTHEM|BLUE|BCBS", case=False, na=False)
sample = pied[big & pied["code"].isin(["45378", "73721", "99285"])]
print(sample[["code", "billing_class", "setting", "payer", "plan", "price", "method"]]
      .sort_values(["code", "payer"]).to_string())