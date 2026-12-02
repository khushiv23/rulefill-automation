import pyodbc

SERVER = r"localhost\SQLEXPRESS"
DATABASE = "RuleFill"


def _conn_str(database):
    return (
        "DRIVER={ODBC Driver 18 for SQL Server};"
        f"SERVER={SERVER};DATABASE={database};"
        "Trusted_Connection=yes;"
        "TrustServerCertificate=yes;"
    )


def create_database():
    # CREATE DATABASE can't run inside a transaction, so autocommit is needed
    conn = pyodbc.connect(_conn_str("master"), autocommit=True)
    conn.execute(f"IF DB_ID('{DATABASE}') IS NULL CREATE DATABASE {DATABASE}")
    conn.close()


def get_connection():
    return pyodbc.connect(_conn_str(DATABASE))


def create_tables():
    conn = get_connection()
    conn.execute("""
        IF OBJECT_ID('items', 'U') IS NULL
        CREATE TABLE items (
            id INT IDENTITY(1,1) PRIMARY KEY,
            item_code VARCHAR(20) UNIQUE,
            description VARCHAR(200),
            item_group VARCHAR(50),
            material VARCHAR(50),
            uom VARCHAR(20),
            warehouse VARCHAR(20),
            tax_code VARCHAR(20),
            hazard_class VARCHAR(30),
            unit_price DECIMAL(10,2),
            status VARCHAR(20) DEFAULT 'pending'
        )
    """)
    conn.commit()
    conn.close()


if __name__ == "__main__":
    create_database()
    create_tables()
    print("Database ready")