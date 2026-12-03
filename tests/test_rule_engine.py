import sys
import pandas as pd

sys.path.insert(0, "src")
import rule_engine as re_


def config():
    return re_.load_rules()


def blank_row(**overrides):
    row = {"item_code": "FST-0001", "description": "Hex bolt 8",
           "item_group": "Fasteners", "material": "Steel",
           "uom": "", "warehouse": "", "tax_code": "", "hazard_class": "",
           "unit_price": "12.5"}
    row.update(overrides)
    return row


def run_validate(row, seen=None):
    return re_.validate(row, config()["validations"],
                        seen if seen is not None else set())


# ---------- rule tests ----------

def test_fasteners_rule_fills_blank_fields():
    row, changes = re_.apply_rules(blank_row(), config()["rules"])
    assert row["uom"] == "Each"
    assert row["warehouse"] == "WH-02"
    assert row["tax_code"] == "GST18"
    assert len(changes) == 4


def test_lubricant_gets_flammable_hazard_class():
    row, _ = re_.apply_rules(blank_row(item_group="Lubricants", material="Oil"),
                             config()["rules"])
    assert row["hazard_class"] == "Flammable"
    assert row["uom"] == "Litre"


def test_raw_material_steel_uses_kg():
    row, _ = re_.apply_rules(blank_row(item_group="Raw Material", material="Steel"),
                             config()["rules"])
    assert row["uom"] == "Kg"
    assert row["warehouse"] == "WH-01"


def test_existing_values_are_never_overwritten():
    row, changes = re_.apply_rules(blank_row(uom="Box"), config()["rules"])
    assert row["uom"] == "Box"
    assert all(c["field"] != "uom" for c in changes)


# ---------- validation tests ----------

def test_good_row_has_no_errors():
    assert run_validate(blank_row()) == []


def test_negative_price_is_rejected():
    assert run_validate(blank_row(unit_price="-5"))


def test_blank_description_is_rejected():
    assert run_validate(blank_row(description=""))


def test_unknown_group_is_rejected():
    assert run_validate(blank_row(item_group="Fastners"))


def test_duplicate_item_code_is_rejected():
    assert run_validate(blank_row(), seen={"FST-0001"})


def test_non_numeric_price_is_rejected():
    assert run_validate(blank_row(unit_price="abc"))


# ---------- end-to-end test ----------

def test_all_planted_errors_are_caught():
    re_.run()
    planted = pd.read_csv("data/planted_errors.csv", dtype=str)
    rejected = pd.read_csv("outputs/rejected_rows.csv", dtype=str)
    assert set(planted["item_code"]) == set(rejected["item_code"])
    assert len(rejected) == len(planted)