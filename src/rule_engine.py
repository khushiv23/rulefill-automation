import json
import os
import pandas as pd

RULES_FILE = "rules/rules.json"
INPUT_FILE = "data/items_raw.csv"


def load_rules(path=RULES_FILE):
    """Read the rules and validation checks from the JSON file."""
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def validate(row, validations, seen_codes):
    """Return a list of problems found in this row (empty list = row is fine)."""
    errors = []
    for v in validations:
        field, check = v["field"], v["check"]
        value = str(row.get(field, "")).strip()

        if check == "unique":
            if value in seen_codes:
                errors.append(f"duplicate {field}: {value}")
        elif check == "not_blank":
            if value == "":
                errors.append(f"{field} is blank")
        elif check == "greater_than":
            try:
                if float(value) <= v["value"]:
                    errors.append(f"{field} must be greater than {v['value']}")
            except ValueError:
                errors.append(f"{field} is not a number")
        elif check == "in_list":
            if value not in v["value"]:
                errors.append(f"{field} '{value}' is not a known value")

    seen_codes.add(str(row.get("item_code", "")).strip())
    return errors


def apply_rules(row, rules):
    """Fill blank fields using the rules. Return the row and a list of changes."""
    changes = []
    for rule in sorted(rules, key=lambda r: r["priority"]):
        matches = all(row.get(f) == val for f, val in rule["when"].items())
        if not matches:
            continue
        for field, new_value in rule["set"].items():
            old_value = row.get(field, "")
            if old_value == "":  # only fill blanks, never overwrite
                row[field] = new_value
                changes.append({
                    "item_code": row["item_code"],
                    "field": field,
                    "old_value": old_value,
                    "new_value": new_value,
                    "rule_id": rule["id"],
                })
    return row, changes


def run():
    config = load_rules()
    df = pd.read_csv(INPUT_FILE, dtype=str, keep_default_na=False)

    seen_codes = set()
    clean_rows, rejected, audit = [], [], []

    for position, record in df.iterrows():
        row = record.to_dict()
        errors = validate(row, config["validations"], seen_codes)
        if errors:
            rejected.append({
                "csv_row": position + 2,  # +2 because of the header line and 1-based counting
                "item_code": row["item_code"],
                "reasons": "; ".join(errors),
            })
            continue
        row, changes = apply_rules(row, config["rules"])
        audit.extend(changes)
        clean_rows.append(row)

    os.makedirs("outputs", exist_ok=True)
    pd.DataFrame(clean_rows).to_csv("outputs/items_clean.csv", index=False)
    pd.DataFrame(rejected).to_csv("outputs/rejected_rows.csv", index=False)
    pd.DataFrame(audit).to_csv("outputs/audit_log.csv", index=False)

    print(f"{len(clean_rows)} clean rows, {len(rejected)} rejected, "
          f"{len(audit)} fields filled")


if __name__ == "__main__":
    run()