import csv
import os
import sys
import time

from selenium import webdriver
from selenium.common.exceptions import (
    StaleElementReferenceException, TimeoutException, WebDriverException)
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from db import get_connection

URL = "http://127.0.0.1:5000/item/new"
FIELDS = ["item_code", "description", "item_group", "material",
          "uom", "warehouse", "tax_code", "hazard_class", "unit_price"]
MAX_RETRIES = 3


def start_browser():
    """Try Chrome first, then fall back to Edge (preinstalled on Windows)."""
    try:
        return webdriver.Chrome()
    except WebDriverException:
        return webdriver.Edge()


def enter_item(driver, wait, item):
    """Fill the form for one item and return the message the page shows."""
    driver.get(URL)
    wait.until(EC.presence_of_element_located((By.ID, "item_code")))
    for field in FIELDS:
        box = driver.find_element(By.ID, field)
        box.clear()
        box.send_keys(str(item[field]))
    save = driver.find_element(By.ID, "save")
    save.click()
    wait.until(EC.staleness_of(save))  # wait until the old page is gone
    wait.until(lambda d: d.find_element(By.ID, "message").text.strip() != "")
    return driver.find_element(By.ID, "message").text.strip()


def enter_with_retry(driver, wait, item):
    """Try up to MAX_RETRIES times if the browser step itself fails."""
    last_error = ""
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            return enter_item(driver, wait, item)
        except (TimeoutException, WebDriverException) as exc:
            last_error = f"browser error (attempt {attempt}): {type(exc).__name__}"
            time.sleep(1)
    return f"ERROR: {last_error}"


def run(limit=None):
    conn = get_connection()
    cur = conn.cursor()
    top = f"TOP {int(limit)}" if limit else ""
    cur.execute(f"""SELECT {top} item_code, description, item_group, material,
                           uom, warehouse, tax_code, hazard_class, unit_price
                    FROM items WHERE status = 'pending' ORDER BY id""")
    columns = [c[0] for c in cur.description]
    items = [dict(zip(columns, row)) for row in cur.fetchall()]
    print(f"{len(items)} pending items to enter")

    driver = start_browser()
    wait = WebDriverWait(driver, 10,
                         ignored_exceptions=(StaleElementReferenceException,))
    done, failures = 0, []
    started = time.time()

    try:
        for item in items:
            message = enter_with_retry(driver, wait, item)
            if message.startswith("SAVED") or "already exists" in message:
                status = "entered"
                done += 1
            else:
                status = "failed"
                failures.append((item["item_code"], message))
            cur.execute("UPDATE items SET status = ? WHERE item_code = ?",
                        status, item["item_code"])
            conn.commit()
    finally:
        driver.quit()
        conn.close()

    elapsed = time.time() - started
    os.makedirs("outputs", exist_ok=True)
    with open("outputs/selenium_failures.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["item_code", "message"])
        writer.writerows(failures)

    per_record = elapsed / len(items) if items else 0
    print(f"Entered: {done}, Failed: {len(failures)}")
    print(f"Total time: {elapsed:.1f} s, {per_record:.2f} s per record")


if __name__ == "__main__":
    # Optional: python3.13 src/automate.py 10   (only do 10 items, for testing)
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else None
    run(limit)