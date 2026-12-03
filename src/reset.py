from db import get_connection

conn = get_connection()
conn.execute("UPDATE items SET status = 'pending'")
conn.execute("IF OBJECT_ID('erp_items','U') IS NOT NULL DELETE FROM erp_items")
conn.commit()
conn.close()
print("Reset done: all items pending, ERP table cleared")