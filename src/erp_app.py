import pyodbc
from flask import Flask, request, render_template_string
from db import get_connection

app = Flask(__name__)

FIELDS = ["item_code", "description", "item_group", "material",
          "uom", "warehouse", "tax_code", "hazard_class", "unit_price"]

PAGE = """
<!doctype html>
<html>
<head><title>Simulated ERP - Item Master</title></head>
<body style="font-family: Arial; max-width: 500px; margin: 30px auto;">
  <h2>Item Master Data (simulated ERP)</h2>
  <form method="post" action="/item/new">
    {% for f in fields %}
      <p><label>{{ f }}<br>
      <input type="text" id="{{ f }}" name="{{ f }}" style="width:100%"></label></p>
    {% endfor %}
    <button type="submit" id="save">Save item</button>
  </form>
  <p id="message"><b>{{ message }}</b></p>
  <p><a href="/entries">View saved entries</a></p>
</body>
</html>
"""


def setup():
    conn = get_connection()
    conn.execute("""
        IF OBJECT_ID('erp_items', 'U') IS NULL
        CREATE TABLE erp_items (
            id INT IDENTITY(1,1) PRIMARY KEY,
            item_code VARCHAR(20) UNIQUE,
            description VARCHAR(200),
            item_group VARCHAR(50),
            material VARCHAR(50),
            uom VARCHAR(20),
            warehouse VARCHAR(20),
            tax_code VARCHAR(20),
            hazard_class VARCHAR(30),
            unit_price DECIMAL(10,2)
        )
    """)
    conn.commit()
    conn.close()


@app.route("/item/new", methods=["GET", "POST"])
def new_item():
    message = ""
    if request.method == "POST":
        data = {f: request.form.get(f, "").strip() for f in FIELDS}
        if not data["item_code"] or not data["description"]:
            message = "ERROR: item_code and description are required"
        else:
            try:
                conn = get_connection()
                conn.execute(
                    """INSERT INTO erp_items
                       (item_code, description, item_group, material, uom,
                        warehouse, tax_code, hazard_class, unit_price)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    *[data[f] if f != "unit_price" else float(data[f]) for f in FIELDS],
                )
                conn.commit()
                conn.close()
                message = f"SAVED: {data['item_code']}"
            except pyodbc.IntegrityError:
                message = f"ERROR: {data['item_code']} already exists"
            except ValueError:
                message = "ERROR: unit_price must be a number"
    return render_template_string(PAGE, fields=FIELDS, message=message)


@app.route("/entries")
def entries():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM erp_items")
    count = cur.fetchone()[0]
    conn.close()
    return f"<h3>Saved entries: <span id='count'>{count}</span></h3>"


if __name__ == "__main__":
    setup()
    app.run(port=5000)