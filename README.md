# RuleFill: Rule-Based Data Entry Automation

A Python tool that applies business rules to raw item master data, validates it, stores it in SQL Server, and enters it into a simulated ERP screen using Selenium. It then checks that what the ERP received matches the database.

I built this to practise the kind of workflow described in Rolls-Royce's Digital & Automation internship: populating dependent ERP fields from business rules, testing and validating the result, and measuring the effect.

> All data is generated sample data. The ERP is a simulated Flask app I wrote. It is not SAP and uses none of SAP's code. The warehouse names, tax codes and rules are made up for the demo.

## How it works

```
items_raw.csv --> rule engine --> SQL Server --> Selenium --> simulated ERP --> read-back check
                  (rules.json)                                                   (verify.py)
                     |
         audit_log.csv + rejected_rows.csv
```

1. **Rule engine** (`rule_engine.py`) validates each row and fills blank dependent fields (unit of measure, warehouse, tax code, hazard class) from rules in `rules/rules.json`. It never overwrites a value a person already entered.
2. **Audit log**: every field change is recorded with its old value, new value and the rule that made it. Rejected rows are saved with the reason.
3. **SQL Server** stores the cleaned items and a status for each one (`pending`, `entered`, `failed`).
4. **Selenium** (`automate.py`) enters each pending item in the ERP form, using explicit waits and retries. Because the status is stored in the database, a run that stops can be restarted without duplicating entries.
5. **Verification** (`verify.py`) compares the database with what the ERP actually holds.

## Results

| Measure | Result |
|---|---|
| Records processed | 180 |
| Planted errors caught | 20 of 20 |
| Fields filled by rules | 720 |
| Entry time per record, manual | about 12 s (timed on 10 records) |
| Entry time per record, automated | 0.72 s |
| Entries verified against the ERP | 180 of 180, 0 mismatches |
| Automated tests | 11 passing |

![ERP form](docs/erp_form.png)
![Run results](docs/run_results.png)

## Defects found while building

- **False pass in the verifier:** `verify.py` reported success when it had checked zero rows. It now reports that nothing was verified.
- **Stale element race condition:** 2 of 180 items were wrongly marked as failed, although the ERP had saved them. The read-back check exposed this. The cause was reading the result message while the page was reloading. I fixed it by waiting for the old page to go away before reading the message. After the fix, a clean run entered 180 of 180 items.

## Tech stack
Python 3.13, pandas, Selenium, Flask, SQL Server Express (pyodbc), pytest

## Run it
1. Install SQL Server Express and the ODBC Driver 18, then run `pip install selenium flask pandas openpyxl pytest pyodbc`.
2. `python src/make_data.py` creates the sample data.
3. `python src/rule_engine.py` applies the rules and writes the outputs.
4. `python src/db.py` and then `python src/load_to_db.py` create the database and load the data.
5. In one terminal run `python src/erp_app.py`. In another run `python src/automate.py`, then `python src/verify.py`.
6. `python -m pytest tests -v` runs the tests.

## Limitations
- The ERP is simulated, so the Selenium selectors would need changing for a real system.
- The rules support simple matching on field values and fill blanks only.
- It has been tested on 180 generated records, not real company data.
- The manual timing comes from one test on 10 records, so treat it as an estimate.