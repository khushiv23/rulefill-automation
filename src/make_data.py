import random
import pandas as pd

random.seed(42)

groups = {
    "Fasteners":    ("FST", ["Hex bolt", "Nut", "Washer", "Screw"], "Steel"),
    "Bearings":     ("BRG", ["Ball bearing", "Roller bearing"], "Steel"),
    "Seals":        ("SEL", ["O-ring", "Gasket", "Oil seal"], "Rubber"),
    "Electrical":   ("ELC", ["Relay", "Connector", "Cable"], "Copper"),
    "Lubricants":   ("LUB", ["Grease", "Engine oil", "Hydraulic oil"], "Oil"),
    "Raw Material": ("RAW", ["Steel rod", "Steel sheet", "Alloy bar"], "Steel"),
}

rows = []
for i in range(1, 201):
    group = random.choice(list(groups))
    prefix, names, material = groups[group]
    rows.append({
        "item_code": f"{prefix}-{i:04d}",
        "description": f"{random.choice(names)} {random.randint(2, 40)}",
        "item_group": group,
        "material": material,
        "uom": "", "warehouse": "", "tax_code": "", "hazard_class": "",
        "unit_price": round(random.uniform(1, 500), 2),
    })

df = pd.DataFrame(rows)

# Plant errors (about 10 percent) and record exactly what was broken
planted = []
bad = random.sample(range(1, len(df)), 20)
for n, idx in enumerate(bad):
    kind = n % 4
    if kind == 0:
        df.loc[idx, "unit_price"] = -5
        planted.append((df.loc[idx, "item_code"], "negative price"))
    elif kind == 1:
        df.loc[idx, "item_group"] = "Fastners"
        planted.append((df.loc[idx, "item_code"], "unknown group"))
    elif kind == 2:
        df.loc[idx, "description"] = ""
        planted.append((df.loc[idx, "item_code"], "blank description"))
    else:
        df.loc[idx, "item_code"] = df.loc[0, "item_code"]
        planted.append((df.loc[idx, "item_code"], "duplicate code"))

df.to_csv("data/items_raw.csv", index=False)
pd.DataFrame(planted, columns=["item_code", "error"]).to_csv(
    "data/planted_errors.csv", index=False)
print(f"{len(df)} rows written, {len(planted)} errors planted")