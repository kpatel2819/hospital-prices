import pandas as pd
from pathlib import Path
import yaml
from storage import download_if_missing

def read_raw(path):
    return pd.read_csv(path, skiprows=2, dtype = str, encoding="utf-8-sig", low_memory = False)

def standardize(tall, hospital): #into 10 cols 
    parts = []
    for i in range(1,5):
        if f"code|{i}" not in tall.columns:
            continue 
        part = tall[tall[f"code|{i}|type"].isin(["CPT", "HCPCS"])]
        parts.append(pd.DataFrame({
            "hospital": hospital,
            "code": part[f"code|{i}"],
            "description": part["description"],
            "setting": part["setting"],
            "billing_class" : part.get("billing_class"),
            "modifiers" : part.get("modifiers"),
            "payer": part["payer_name"],
            "plan": part["plan_name"],
            "price": pd.to_numeric(
                part["standard_charge|negotiated_dollar"], errors="coerce"
            ),
            "method": part["standard_charge|methodology"],
        }))
    return pd.concat(parts, ignore_index=True).drop_duplicates()

def clean_tall (path, hospital):
    raw = read_raw(path)
    return standardize(raw[raw["payer_name"].notna()], hospital)

#need for grady, has different format than the other two (also has partial charges)
def clean_wide(path, hospital):
    raw = read_raw(path)
    base_cols = [c for c in raw if c.startswith("code|")] + ["description", "setting", "billing_class", "modifiers"] # all shares
    price_cols = [c for c in raw if c.endswith("|negotiated_dollar")]
    tables = []
    for price_col in price_cols: #builds small table per plan
        _, payer, plan, _ = price_col.split("|")
        method_col = f"standard_charge|{payer}|{plan}|methodology"
        table = raw[base_cols].copy()
        table["payer_name"] = payer
        table["plan_name"] = plan
        table["standard_charge|negotiated_dollar"] = raw[price_col]
        table["standard_charge|methodology"] = raw[method_col]
        tables.append(table[raw[price_col].notna() | raw[method_col].notna()])

    return standardize(pd.concat(tables, ignore_index=True), hospital)

def clean_all(config_path): #brings all together sends fields to respective funcs
    with open(config_path) as f:
        hospitals = yaml.safe_load(f)
        cleaners = {"tall": clean_tall, "wide": clean_wide}
        tables = []
        for h in hospitals:
            clean = cleaners[h["layout"]]
            tables.append(clean(download_if_missing(h), h["name"]))
        return pd.concat(tables, ignore_index=True)
        


if __name__ == "__main__":
    prices = clean_all('config/hospitals.yml')
    print(prices.shape)
    print(prices["hospital"].value_counts())
    check = prices[
        (prices["code"] == "73721")
        & (prices["payer"] == "Aetna")
        & (prices["billing_class"] != "professional")
        & (prices["modifiers"].isna())
    ]
    print(check[["hospital", "plan", "price", "method"]])

    Path("data/clean").mkdir(parents=True, exist_ok=True)
    prices.to_parquet("data/clean/prices.parquet", index=False)
 
