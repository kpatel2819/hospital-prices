import ijson
import pandas as pd
from pathlib import Path
import yaml
from storage import download_if_missing

def read_raw(path):
    return pd.read_csv(path, skiprows=2, dtype=str, encoding="utf-8-sig", low_memory=False)

def standardize(tall, hospital): #into 10 cols
    parts = []
    for i in range(1, 5):
        if f"code|{i}" not in tall.columns:
            continue
        part = tall[tall[f"code|{i}|type"].isin(["CPT", "HCPCS"])]
        parts.append(pd.DataFrame({
            "hospital": hospital,
            "code": part[f"code|{i}"],
            "description": part["description"],
            "setting": part["setting"],
            "billing_class": part.get("billing_class"),
            "modifiers": part.get("modifiers"),
            "payer": part["payer_name"],
            "plan": part["plan_name"],
            "price": pd.to_numeric(
                part["standard_charge|negotiated_dollar"], errors="coerce"
            ),
            "method": part["standard_charge|methodology"],
        }))
    return pd.concat(parts, ignore_index=True).drop_duplicates()

#revenue codes 096-098 mean doctor fees, for files with no billing_class column
def add_billing_class(raw):
    is_doctor = pd.Series(False, index=raw.index)
    for i in range(1, 5):
        if f"code|{i}" not in raw.columns:
            continue
        is_rc = raw[f"code|{i}|type"] == "RC"
        is_doctor |= is_rc & raw[f"code|{i}"].str.startswith(("096", "097", "098"), na=False)
    raw["billing_class"] = is_doctor.map({True: "professional", False: "facility"})

def clean_tall(path, hospital):
    raw = read_raw(path)
    raw = raw[raw["payer_name"].notna()].copy()
    if "billing_class" not in raw.columns:
        add_billing_class(raw)
    #piedmont adds an id to names, like KAISER [10500]
    raw["payer_name"] = raw["payer_name"].str.replace(r"\s*\[\d+\]$", "", regex=True)
    return standardize(raw, hospital)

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

#need for northside, prices are nested in json
JSON_COLUMNS = [
    "code|1", "code|1|type", "description", "setting", "billing_class",
    "modifiers", "payer_name", "plan_name",
    "standard_charge|negotiated_dollar", "standard_charge|methodology",
]

#northside labels many prices "other", but its notes say how they're really set
def true_method(method, note):
    if method != "other" or not note:
        return method
    if "Charges In" in note or "Gross Charges" in note:
        return "percent of total billed charges"
    if "Units in Service Type *" in note or "of the table base rate" in note:
        return "fee schedule"
    return "other"

#northside leaves billing_class blank, but revenue codes 096-098 mean doctor fees
def find_billing_class(charge, code_information):
    if charge.get("billing_class"):
        return charge["billing_class"]
    revenue_codes = [c["code"] for c in code_information if c["type"] == "RC"]
    if any(rc.startswith(("096", "097", "098")) for rc in revenue_codes):
        return "professional"
    return "facility" if revenue_codes else None

def clean_json(path, hospital):
    rows = []
    with open(path, "rb") as f:
        items = ijson.items(f, "standard_charge_information.item", use_float=True)
        for item in items:
            codes = [c for c in item["code_information"]
                     if c["type"] in ("CPT", "HCPCS")]
            for code in codes:
                for charge in item["standard_charges"]:
                    billing_class = find_billing_class(charge, item["code_information"])
                    modifiers = ",".join(charge.get("modifier_code") or []) or None
                    for p in charge.get("payers_information", []):
                        method = true_method(
                            p.get("methodology"), p.get("additional_payer_notes")
                        )
                        rows.append((
                            code["code"], code["type"], item["description"],
                            charge["setting"], billing_class, modifiers,
                            p["payer_name"], p["plan_name"],
                            p.get("standard_charge_dollar"), method,
                        ))
    return standardize(pd.DataFrame(rows, columns=JSON_COLUMNS), hospital)

def clean_all(config_path): #brings all together sends fields to respective funcs
    with open(config_path) as f:
        hospitals = yaml.safe_load(f)
    cleaners = {"tall": clean_tall, "wide": clean_wide, "json": clean_json}
    tables = []
    for h in hospitals:
        clean = cleaners[h["layout"]]
        tables.append(clean(download_if_missing(h), h["name"]))
    return pd.concat(tables, ignore_index=True)

if __name__ == "__main__":
    prices = clean_all("config/hospitals.yml")
    print(prices.shape)
    print(prices["hospital"].value_counts())
    check = prices[
        (prices["code"] == "73721")
        & (prices["payer"] == "Aetna")
        & (prices["billing_class"] != "professional")
        & (prices["modifiers"].isna())
    ]
    print(check[["hospital", "setting", "billing_class", "plan", "price", "method"]].to_string())

    Path("data/clean").mkdir(parents=True, exist_ok=True)
    prices.to_parquet("data/clean/prices.parquet", index=False)