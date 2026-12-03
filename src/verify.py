from db import get_connection


def verify():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM items WHERE status = 'entered'")
    entered = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM erp_items")
    in_erp = cur.fetchone()[0]

    cur.execute("""
        SELECT COUNT(*) FROM items i
        JOIN erp_items e ON i.item_code = e.item_code
        WHERE i.description <> e.description
           OR i.item_group  <> e.item_group
           OR i.material    <> e.material
           OR i.uom         <> e.uom
           OR i.warehouse   <> e.warehouse
           OR i.tax_code    <> e.tax_code
           OR i.hazard_class <> e.hazard_class
           OR i.unit_price  <> e.unit_price
    """)
    mismatches = cur.fetchone()[0]
    conn.close()

    print(f"Marked entered: {entered}")
    print(f"Rows in ERP:    {in_erp}")
    print(f"Mismatched rows: {mismatches}")
    print("VERIFIED: all data matches" if entered == in_erp and mismatches == 0
          else "CHECK NEEDED: counts or values differ")


if __name__ == "__main__":
    verify()