import sqlite3

def init_db():
    conn = sqlite3.connect("bike.db")
    cursor = conn.cursor()

    #______Customer Table______
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS customers(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        phone TEXT,
        bike_no TEXT UNIQUE,
        current_km INTEGER
    )
    """)

    #____Services Table____
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS services(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_id INTEGER,
        service_date TEXT,
        work_done TEXT,
        cost REAL,
        paid INTEGER DEFAULT 0,
        FOREIGN KEY(customer_id) REFERENCES customers(id)
    )
    """)

    #____Payments Table____
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS payments(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER,
            amount REAL,
            payment_date TEXT,
            notes TEXT,
            FOREIGN KEY(customer_id) REFERENCES customers(id)
    )
    """)

    #________Stock Items Table______
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS stock_items(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        item_name TEXT UNIQUE NOT NULL,
        quantity REAL DEFAULT 0,
        unit TEXT,
        main_alert_level REAL DEFAULT 5,
        price_per_unit REAL DEFAULT 0
    )
    """)

    #_Existing DB add Paid Colum
    try:
        cursor.execute("ALTER TABLE services ADD COLUMN paid INTEGER DEFAULT 0")
    except:
        pass

    try:
        cursor.execute("ALTER TABLE services ADD COLUMN stock_item TEXT")
    except:
        pass

    try:
        cursor.execute("ALTER TABLE services ADD COLUMN stock_qty REAL DEFAULT 0")
    except:
        pass

    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
    print("Database Ready")