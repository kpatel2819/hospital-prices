import ijson

plans = {"Cigna", "UHC HMO/POS/PPO", "BCBS_HMO", "Aetna HMO/POS/PPO"}

with open("data/raw/northside.json", "rb") as f:
    items = ijson.items(f, "standard_charge_information.item", use_float=True)
    for item in items:
        codes = {c["code"] for c in item["code_information"] if c["type"] == "CPT"}
        if not codes & {"45378", "99285"}:
            continue
        print("\n", item["description"], [(c["type"], c["code"]) for c in item["code_information"]])
        for charge in item["standard_charges"]:
            print("  ", charge["setting"], charge.get("modifier_code"), charge.get("gross_charge"))
            for p in charge.get("payers_information", []):
                if p["plan_name"] in plans:
                    note = (p.get("additional_payer_notes") or "")[:150]
                    print("     ", p["plan_name"], p.get("standard_charge_dollar"), p.get("methodology"), "|", note)