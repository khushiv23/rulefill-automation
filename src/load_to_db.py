import pandas as pd
from db import get_connection, create_tables


def load():
    create_tables()
    df = pd.read_csv("outputs/items_clean.csv", dtype=str, keep_default_na=False)

    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM items")  # start fresh on every load

    for _, r in df.iterrows():
        cur.execute(
            """INSERT INTO items
               (item_code, description, item_group, material, uom,
                warehouse, tax_code, hazard_class, unit_price)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            r["item_code"], r["description"], r["item_group"], r["material"],
            r["uom"], r["warehouse"], r["tax_code"], r["hazard_class"],
            float(r["unit_price"]),
        )
    conn.commit()

    cur.execute("SELECT COUNT(*) FROM items")
    print(f"{cur.fetchone()[0]} rows loaded into SQL Server")
    conn.close()


if __name__ == "__main__":
    load()