import sqlite3

DB = "bike.db"


# ── Customer Functions ──────────────────────────────────────────────

def add_customer(name, phone, bike_no, km):
    """Add a new customer. Returns (True, msg) or (False, error_msg)."""
    if not name or not bike_no:
        return False, "Name and Bike No are required."
    try:
        conn = sqlite3.connect(DB)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO customers(name, phone, bike_no, current_km) VALUES(?,?,?,?)",
            (name.strip(), phone.strip(), bike_no.strip().upper(), km)
        )
        conn.commit()
        return True, f"Customer '{name}' added successfully!"
    except sqlite3.IntegrityError:
        return False, f"Bike No '{bike_no}' already exists."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def view_customers():
    """Return all customers as a list of tuples."""
    try:
        conn = sqlite3.connect(DB)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM customers ORDER BY name")
        return cursor.fetchall()
    except Exception as e:
        print("DB Error:", e)
        return []
    finally:
        conn.close()


def search_customer(bike_no):
    """Search by bike number. Returns a single row tuple or None."""
    if not bike_no:
        return None
    try:
        conn = sqlite3.connect(DB)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM customers WHERE bike_no=?",
            (bike_no.strip().upper(),)
        )
        return cursor.fetchone()
    except Exception as e:
        print("DB Error:", e)
        return None
    finally:
        conn.close()


def search_customers_by_name(name):
    """Search by partial name. Returns list of matching rows."""
    try:
        conn = sqlite3.connect(DB)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM customers WHERE name LIKE ?",
            (f"%{name.strip()}%",)
        )
        return cursor.fetchall()
    except Exception as e:
        print("DB Error:", e)
        return []
    finally:
        conn.close()


def update_customer(bike_no, name, phone, km):
    """Update customer details. Returns (True, msg) or (False, error_msg)."""
    if not bike_no:
        return False, "Bike No is required."
    try:
        conn = sqlite3.connect(DB)
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE customers SET name=?, phone=?, current_km=? WHERE bike_no=?",
            (name.strip(), phone.strip(), km, bike_no.strip().upper())
        )
        if cursor.rowcount == 0:
            return False, f"No customer found with Bike No '{bike_no}'."
        conn.commit()
        return True, "Customer updated successfully!"
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def delete_customer(bike_no):
    """Delete a customer by bike number. Returns (True, msg) or (False, error_msg)."""
    if not bike_no:
        return False, "Bike No is required."
    try:
        conn = sqlite3.connect(DB)
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM customers WHERE bike_no=?",
            (bike_no.strip().upper(),)
        )
        if cursor.rowcount == 0:
            return False, f"No customer found with Bike No '{bike_no}'."
        conn.commit()
        return True, "Customer deleted successfully!"
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


# ── Service Functions ───────────────────────────────────────────────

def add_service(bike_no, service_date, work_done, cost,
                 stock_item=None, stock_qty=0):
    """Add a service record. Optionally reduce stock."""
    if not bike_no or not service_date or not work_done:
        return False, "Bike No, Date, and Work Done are required."
    try:
        conn = sqlite3.connect(DB)
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM customers WHERE bike_no=?",
                       (bike_no.strip().upper(),))
        customer = cursor.fetchone()
        if not customer:
            return False, f"No customer found with Bike No '{bike_no}'."

        clean_stock_item = stock_item if stock_item and stock_item != "-- None --" else None

        cursor.execute(
            """INSERT INTO services
               (customer_id, service_date, work_done, cost, stock_item, stock_qty)
               VALUES(?,?,?,?,?,?)""",
            (customer[0], service_date, work_done.strip(), float(cost),
             clean_stock_item,
             float(stock_qty) if stock_qty else 0)
        )
        conn.commit()

        # ── Stock কমাও ──
        if clean_stock_item and float(stock_qty) > 0:
            ok, msg = reduce_stock(clean_stock_item, stock_qty)
            if not ok:
                return True, f"Service added! কিন্তু stock কমাতে সমস্যা: {msg}"

        return True, "Service record added successfully!"
    except ValueError:
        return False, "Cost must be a valid number."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def view_service_history(bike_no):
    """Return service history for a bike."""
    if not bike_no:
        return []
    try:
        conn = sqlite3.connect(DB)
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT s.service_date, s.work_done, s.cost, c.bike_no, c.name
            FROM services s
            JOIN customers c ON s.customer_id = c.id
            WHERE c.bike_no=?
            ORDER BY s.service_date DESC
            """,
            (bike_no.strip().upper(),)
        )
        return cursor.fetchall()
    except Exception as e:
        print("DB Error:", e)
        return []
    finally:
        conn.close()


def view_all_services():
    """Return all service records with customer info, including paid/stock data."""
    try:
        conn = sqlite3.connect(DB)
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT s.id, c.name, c.bike_no, s.service_date, s.work_done,
                   s.cost, s.paid, s.stock_item, s.stock_qty
            FROM services s
            JOIN customers c ON s.customer_id = c.id
            ORDER BY s.service_date DESC
            """
        )
        return cursor.fetchall()
    except Exception as e:
        print("DB Error:", e)
        return []
    finally:
        conn.close()


def get_overdue_services(days=30):
    """Bikes whose last service is older than given days."""
    try:
        conn = sqlite3.connect(DB)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT c.name, c.phone, c.bike_no,
                   MAX(s.service_date) as last_service,
                   julianday('now') - julianday(MAX(s.service_date)) as days_ago
            FROM customers c
            JOIN services s ON c.id = s.customer_id
            GROUP BY c.id
            HAVING days_ago >= ?
            ORDER BY days_ago DESC
        """, (days,))
        return cursor.fetchall()
    except Exception as e:
        print("DB Error:", e)
        return []
    finally:
        conn.close()


def update_service(service_id, service_date, work_done, cost):
    """Update an existing service record."""
    if not service_id:
        return False, "Service ID is required."
    try:
        conn = sqlite3.connect(DB)
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE services
            SET service_date=?, work_done=?, cost=?
            WHERE id=?
        """, (service_date, work_done, float(cost), int(service_id)))
        if cursor.rowcount == 0:
            return False, "No service record found."
        conn.commit()
        return True, "Service updated successfully!"
    except ValueError:
        return False, "Cost must be a valid number."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def delete_service(service_id):
    """Delete a service record by ID."""
    if not service_id:
        return False, "Service ID is required."
    try:
        conn = sqlite3.connect(DB)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM services WHERE id=?", (int(service_id),))
        if cursor.rowcount == 0:
            return False, "No service record found."
        conn.commit()
        return True, "Service deleted successfully!"
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


# ── Due Payment Functions ───────────────────────────────────────────

def get_due_amount(bike_no):
    """Total unpaid amount for a bike."""
    if not bike_no:
        return 0
    try:
        conn = sqlite3.connect(DB)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT COALESCE(SUM(s.cost), 0)
            FROM services s
            JOIN customers c ON s.customer_id = c.id
            WHERE c.bike_no=? AND s.paid=0
        """, (bike_no.strip().upper(),))
        return cursor.fetchone()[0]
    except Exception as e:
        print("DB Error:", e)
        return 0
    finally:
        conn.close()


def get_all_dues():
    """List of all customers who have pending dues."""
    try:
        conn = sqlite3.connect(DB)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT c.name, c.phone, c.bike_no,
                   COALESCE(SUM(s.cost), 0) as total_due,
                   COUNT(s.id) as pending_services
            FROM customers c
            JOIN services s ON c.id = s.customer_id
            WHERE s.paid = 0
            GROUP BY c.id
            HAVING total_due > 0
            ORDER BY total_due DESC
        """)
        return cursor.fetchall()
    except Exception as e:
        print("DB Error:", e)
        return []
    finally:
        conn.close()


def add_payment(bike_no, amount, notes=""):
    """Record a payment and mark services as paid (oldest first)."""
    if not bike_no:
        return False, "Bike No is required."
    try:
        amount = float(amount)
    except (ValueError, TypeError):
        return False, "Amount must be a valid number."

    if amount <= 0:
        return False, "Amount must be greater than 0."

    try:
        conn = sqlite3.connect(DB)
        cursor = conn.cursor()

        cursor.execute(
            "SELECT id FROM customers WHERE bike_no=?",
            (bike_no.strip().upper(),)
        )
        customer = cursor.fetchone()
        if not customer:
            return False, f"Bike No '{bike_no}' পাওয়া যায়নি।"

        customer_id = customer[0]

        from datetime import date
        cursor.execute(
            "INSERT INTO payments(customer_id, amount, payment_date, notes) VALUES(?,?,?,?)",
            (customer_id, amount, date.today().isoformat(), str(notes))
        )

        cursor.execute(
            """
            SELECT id, cost FROM services
            WHERE customer_id=? AND paid=0
            ORDER BY service_date ASC
            """,
            (customer_id,)
        )
        unpaid = cursor.fetchall()

        remaining = amount
        for svc_id, cost in unpaid:
            if remaining <= 0:
                break
            cost = float(cost)
            if remaining >= cost:
                cursor.execute(
                    "UPDATE services SET paid=1 WHERE id=?",
                    (int(svc_id),)
                )
                remaining -= cost
            else:
                new_cost = cost - remaining
                cursor.execute(
                    "UPDATE services SET cost=? WHERE id=?",
                    (new_cost, int(svc_id))
                )
                remaining = 0

        conn.commit()
        return True, f"Rs.{amount:,.0f} payment recorded successfully!"
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def mark_service_paid(service_id):
    """Mark a specific service as paid."""
    if not service_id:
        return False, "Service ID is required."
    try:
        conn = sqlite3.connect(DB)
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE services SET paid=1 WHERE id=?",
            (int(service_id),)
        )
        if cursor.rowcount == 0:
            return False, "No service record found."
        conn.commit()
        return True, "Service marked as paid ✅"
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def get_payment_history(bike_no):
    """Payment history for a specific bike."""
    if not bike_no:
        return []
    try:
        conn = sqlite3.connect(DB)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT p.payment_date, p.amount, p.notes
            FROM payments p
            JOIN customers c ON p.customer_id = c.id
            WHERE c.bike_no=?
            ORDER BY p.payment_date DESC
        """, (bike_no.strip().upper(),))
        return cursor.fetchall()
    except Exception as e:
        print("DB Error:", e)
        return []
    finally:
        conn.close()


# ── Stock Functions ─────────────────────────────────────────────────

def add_stock_item(item_name, quantity, unit, min_alert_level, price_per_unit):
    """Add a new stock item."""
    if not item_name or not unit:
        return False, "Item Name and Unit are required."
    try:
        conn = sqlite3.connect(DB)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO stock_items(item_name, quantity, unit, main_alert_level, price_per_unit)
            VALUES(?,?,?,?,?)
        """, (item_name.strip(), float(quantity), unit.strip(),
              float(min_alert_level), float(price_per_unit)))
        conn.commit()
        return True, f"'{item_name}' added to stock."
    except sqlite3.IntegrityError:
        return False, f"'{item_name}' already exists in stock."
    except ValueError:
        return False, "Quantity, Min Level, and Price must be valid numbers."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def view_stock():
    """Return all stock items."""
    try:
        conn = sqlite3.connect(DB)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM stock_items ORDER BY item_name")
        return cursor.fetchall()
    except Exception as e:
        print("DB Error:", e)
        return []
    finally:
        conn.close()


def update_stock_quantity(item_name, new_quantity):
    """Update quantity of an existing stock item."""
    if not item_name:
        return False, "Item Name is required."
    try:
        conn = sqlite3.connect(DB)
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE stock_items SET quantity=?
            WHERE item_name=?
        """, (float(new_quantity), item_name.strip()))
        if cursor.rowcount == 0:
            return False, f"'{item_name}' not found."
        conn.commit()
        return True, "Stock updated successfully!"
    except ValueError:
        return False, "Quantity must be a valid number."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def reduce_stock(item_name, used_quantity):
    """Reduce stock quantity when used in a service."""
    if not item_name:
        return False, "Item Name is required."
    try:
        conn = sqlite3.connect(DB)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT quantity FROM stock_items WHERE item_name=?",
            (item_name.strip(),)
        )
        result = cursor.fetchone()
        if not result:
            return False, f"'{item_name}' পাওয়া যায়নি stock এ।"

        current_qty = result[0]
        new_qty = current_qty - float(used_quantity)

        if new_qty < 0:
            return False, f"Stock এ পর্যাপ্ত '{item_name}' নেই।"

        cursor.execute(
            "UPDATE stock_items SET quantity=? WHERE item_name=?",
            (new_qty, item_name.strip())
        )
        conn.commit()
        return True, f"'{item_name}' stock থেকে {used_quantity} কমানো হয়েছে।"
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def delete_stock_item(item_name):
    """Delete a stock item."""
    if not item_name:
        return False, "Item Name is required."
    try:
        conn = sqlite3.connect(DB)
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM stock_items WHERE item_name=?",
            (item_name.strip(),)
        )
        if cursor.rowcount == 0:
            return False, f"'{item_name}' not found."
        conn.commit()
        return True, "Stock item deleted successfully!"
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def get_low_stock_items():
    """Items whose quantity is at or below alert level."""
    try:
        conn = sqlite3.connect(DB)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT item_name, quantity, unit, main_alert_level
            FROM stock_items
            WHERE quantity <= main_alert_level
            ORDER BY quantity ASC
        """)
        return cursor.fetchall()
    except Exception as e:
        print("DB Error:", e)
        return []
    finally:
        conn.close()


# ── AI / Prediction Functions ───────────────────────────────────────

def get_service_prediction(bike_no):
    """Suggest upcoming services based on history."""
    if not bike_no:
        return "Bike No দাও।"
    try:
        conn = sqlite3.connect(DB)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT s.work_done, s.service_date,
                   julianday('now') - julianday(s.service_date) as days_ago
            FROM services s
            JOIN customers c ON s.customer_id = c.id
            WHERE c.bike_no = ?
            ORDER BY s.service_date DESC
        """, (bike_no.strip().upper(),))
        rows = cursor.fetchall()
    except Exception as e:
        return f"Error: {e}"
    finally:
        conn.close()

    if not rows:
        return "এই bike এর কোনো service history নেই।"

    suggestions = []
    rules = [
        (["oil"],                30,  "Oil Change"),
        (["brake"],               90,  "Brake"),
        (["spark"],              180, "Spark Plug"),
        (["tyre"],                365, "Tyre"),
        (["chain"],               30,  "Chain Lubrication"),
        (["battery", "bettery"], 180, "Battery"),
    ]

    checked_types = set()

    for work, last_date, days_ago in rows:
        work_lower = work.lower()
        for keywords, interval, name in rules:
            if name in checked_types:
                continue
            if any(kw in work_lower for kw in keywords):
                checked_types.add(name)
                if days_ago >= interval:
                    suggestions.append(
                        f"⚠ {name} due হতে পারে (শেষ {work} হয়েছিল {int(days_ago)} দিন আগে)"
                    )
                else:
                    suggestions.append(
                        f"✅ {name} ঠিক আছে ({int(days_ago)} দিন আগে হয়েছিল)"
                    )

    if not suggestions:
        last_days = rows[0][2]
        if last_days >= 180:
            suggestions.append(f"⚠ General service recommended (শেষ service {int(last_days)} দিন আগে)")
        else:
            suggestions.append(f"✅ Bike ঠিক আছে। শেষ service {int(last_days)} দিন আগে হয়েছিল।")

    return "\n".join(suggestions)