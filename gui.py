import tkinter as tk
from tkinter import ttk, messagebox
import database
import customer as db

# ── Bootstrap DB ───────────────────────────────────────────────────────────────
database.init_db()

# ── Color palette ──────────────────────────────────────────────────────────────
BG        = "#1e1e2e"   # deep navy
PANEL     = "#2a2a3d"   # card bg
ACCENT    = "#f97316"   # orange
ACCENT2   = "#3b82f6"   # blue
SUCCESS   = "#22c55e"   # green
DANGER    = "#ef4444"   # red
WARNING   = "#f59e0b"   # amber
TEXT      = "#e2e8f0"   # light text
MUTED     = "#94a3b8"   # muted text
ENTRY_BG  = "#16213e"
TREE_BG   = "#16213e"
TREE_SEL  = "#f97316"
ROW_ALT   = "#1e2a40"

STOCK_NONE = "-- None --"   # ← single source of truth for the "no stock" choice


class BikeServiceApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Bike Service Management System")
        self.geometry("1150x750")
        self.resizable(True, True)
        self.configure(bg=BG)

        self._apply_styles()
        self._build_sidebar()
        self._build_main_area()

        self.show_dashboard()

    # ── Styling ───────────────────────────────────────────────────────────────

    def _apply_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")

        style.configure("Treeview",
            background=TREE_BG, fieldbackground=TREE_BG,
            foreground=TEXT, rowheight=30,
            font=("Consolas", 11))
        style.configure("Treeview.Heading",
            background=PANEL, foreground=ACCENT,
            font=("Arial", 11, "bold"), relief="flat")
        style.map("Treeview",
            background=[("selected", ACCENT)],
            foreground=[("selected", "white")])

        style.configure("TScrollbar",
            background=PANEL, troughcolor=BG, arrowcolor=MUTED)

    # ── Sidebar ───────────────────────────────────────────────────────────────

    def _build_sidebar(self):
        side = tk.Frame(self, bg=PANEL, width=200)
        side.pack(side="left", fill="y")
        side.pack_propagate(False)

        tk.Label(side, text="🔧", font=("Arial", 32), bg=PANEL, fg=ACCENT).pack(pady=(25, 4))
        tk.Label(side, text="BikeServ", font=("Arial", 16, "bold"), bg=PANEL, fg=TEXT).pack()
        tk.Label(side, text="Management System", font=("Arial", 9), bg=PANEL, fg=MUTED).pack(pady=(0, 25))

        ttk.Separator(side, orient="horizontal").pack(fill="x", padx=15, pady=5)

        nav_items = [
            ("🏠  Dashboard",   self.show_dashboard),
            ("👥  Customers",   self.show_customers),
            ("🔧  Services",    self.show_services),
            ("💰  Due Payment", self.show_due_payment),
            ("📦  Stock",       self.show_stock),
            ("🤖  AI Chat",     self.open_ai_chat),
        ]
        for label, cmd in nav_items:
            btn = tk.Button(side, text=label, command=cmd,
                font=("Arial", 12), bg=PANEL, fg=TEXT,
                activebackground=ACCENT, activeforeground="white",
                bd=0, padx=20, pady=12, anchor="w", cursor="hand2")
            btn.pack(fill="x")
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg="#3a3a55"))
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg=PANEL))

        tk.Label(side, text="v2.1", font=("Arial", 9), bg=PANEL, fg=MUTED).pack(side="bottom", pady=10)

    # ── Main area ─────────────────────────────────────────────────────────────

    def _build_main_area(self):
        self.main = tk.Frame(self, bg=BG)
        self.main.pack(side="left", fill="both", expand=True)

    def _clear_main(self):
        for w in self.main.winfo_children():
            w.destroy()

    # ── PAGE: Dashboard ─────────────────────────────────────────────────────

    def show_dashboard(self):
        self._clear_main()

        # ── Header ──
        hdr = tk.Frame(self.main, bg=BG)
        hdr.pack(fill="x", padx=25, pady=(20, 10))
        tk.Label(hdr, text="Dashboard", font=("Arial", 20, "bold"),
                 bg=BG, fg=TEXT).pack(side="left")

        # ── Stats Cards ──
        stats_frame = tk.Frame(self.main, bg=BG)
        stats_frame.pack(fill="x", padx=25, pady=(10, 15))

        import sqlite3
        from datetime import date

        try:
            conn = sqlite3.connect("bike.db")
            cursor = conn.cursor()

            cursor.execute("SELECT COUNT(*) FROM customers")
            total_customers = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM services")
            total_services = cursor.fetchone()[0]

            cursor.execute("SELECT COALESCE(SUM(cost),0) FROM services")
            total_income = cursor.fetchone()[0]

            today = date.today().isoformat()
            cursor.execute("SELECT COUNT(*) FROM services WHERE service_date=?", (today,))
            today_services = cursor.fetchone()[0]

            cursor.execute("SELECT COALESCE(SUM(cost),0) FROM services WHERE service_date=?", (today,))
            today_income = cursor.fetchone()[0]

            cursor.execute("SELECT COALESCE(SUM(cost),0) FROM services WHERE paid=0")
            total_due = cursor.fetchone()[0]
        except Exception as e:
            messagebox.showerror("Database Error", str(e))
            total_customers = total_services = today_services = 0
            total_income = today_income = total_due = 0
        finally:
            conn.close()

        cards = [
            ("👥", "Customers",      str(total_customers),      ACCENT2),
            ("🔧", "Services",       str(total_services),       SUCCESS),
            ("💰", "Income",         f"₹{total_income:,.0f}",   ACCENT),
            ("📅", "Today Services", str(today_services),       WARNING),
            ("💵", "Today Income",   f"₹{today_income:,.0f}",   DANGER),
            ("💸", "Total Due",      f"Rs.{total_due:,.0f}",    DANGER),
        ]

        for icon, label, value, color in cards:
            c = tk.Frame(stats_frame, bg=PANEL, width=155, height=100)
            c.pack(side="left", padx=(0, 10), pady=5)
            c.pack_propagate(False)

            tk.Label(c, text=icon, font=("Arial", 18), bg=PANEL, fg=color).pack(pady=(10, 2))
            tk.Label(c, text=value, font=("Arial", 14, "bold"), bg=PANEL, fg=color).pack()
            tk.Label(c, text=label, font=("Arial", 8), bg=PANEL, fg=MUTED).pack()

        # ── Low Stock Alert ──
        low_stock = db.get_low_stock_items()
        if low_stock:
            alert_frame = tk.Frame(self.main, bg=BG)
            alert_frame.pack(fill="x", padx=25, pady=(5, 5))

            tk.Label(alert_frame, text="⚠ Low Stock Alert",
                     font=("Arial", 14, "bold"),
                     bg=BG, fg=DANGER).pack(anchor="w")

            for item in low_stock:
                name, qty, unit, _min_level = item
                text = f"{name} — শুধু {qty:.0f} {unit} বাকি আছে!"
                tk.Label(self.main, text=text,
                         font=("Arial", 11),
                         bg=BG, fg=DANGER).pack(padx=25, pady=1, anchor="w")

        # ── Service Overdue ──
        overdue = db.get_overdue_services(30)

        if overdue:
            reminder_hdr = tk.Frame(self.main, bg=BG)
            reminder_hdr.pack(fill="x", padx=25, pady=(10, 5))

            tk.Label(reminder_hdr, text="Service Overdue",
                     font=("Arial", 14, "bold"),
                     bg=BG, fg=DANGER).pack(side="left")
            tk.Label(reminder_hdr,
                     text=f"({len(overdue)} bike(s) due for service)",
                     font=("Arial", 10),
                     bg=BG, fg=MUTED).pack(side="left", padx=10)

            r_frame = tk.Frame(self.main, bg=BG)
            r_frame.pack(fill="x", padx=25, pady=(0, 10))

            r_cols = ("Name", "Phone", "Bike No", "Last Service", "Days Ago")
            r_tree = ttk.Treeview(r_frame, columns=r_cols, show="headings", height=4)

            r_widths = [160, 120, 120, 120, 100]
            for col, w in zip(r_cols, r_widths):
                r_tree.heading(col, text=col)
                r_tree.column(col, width=w, anchor="center")

            r_tree.tag_configure("overdue", background="#3d1515", foreground="#ef4444")

            for row in overdue:
                r_tree.insert("", "end",
                              values=(row[0], row[1], row[2], row[3], f"{int(row[4])} days"),
                              tags=("overdue",))

            def on_overdue_select(event):
                sel = r_tree.selection()
                if not sel:
                    return
                vals = r_tree.item(sel[0], "values")
                bike_no = vals[2]
                name = vals[0]
                self._quick_add_service(bike_no, name)

            r_tree.bind("<<TreeviewSelect>>", on_overdue_select)
            r_tree.pack(fill="x")
        else:
            tk.Label(self.main,
                     text="✅ All bikes are up to date with service!",
                     font=("Arial", 12),
                     bg=BG, fg=SUCCESS).pack(padx=25, pady=10, anchor="w")

        # ── Recent Services (last 30 days) ──
        tk.Label(self.main, text="Recent Services",
                 font=("Arial", 14, "bold"),
                 bg=BG, fg=TEXT).pack(padx=25, pady=(10, 5), anchor="w")

        tree_frame = tk.Frame(self.main, bg=BG)
        tree_frame.pack(fill="both", expand=True, padx=25, pady=(0, 20))

        cols = ("Customer", "Bike No", "Date", "Work Done", "Cost (₹)")
        dash_tree = ttk.Treeview(tree_frame, columns=cols, show="headings", height=10)

        widths = [160, 110, 110, 300, 100]
        for col, w in zip(cols, widths):
            dash_tree.heading(col, text=col)
            dash_tree.column(col, width=w, anchor="center")

        dash_tree.tag_configure("alt", background=ROW_ALT)

        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=dash_tree.yview)
        dash_tree.configure(yscrollcommand=vsb.set)
        dash_tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        from datetime import timedelta
        thirty_days_ago = (date.today() - timedelta(days=30)).isoformat()

        try:
            conn2 = sqlite3.connect("bike.db")
            cursor2 = conn2.cursor()
            cursor2.execute("""
                SELECT c.name, c.bike_no, s.service_date, s.work_done, s.cost
                FROM services s
                JOIN customers c ON s.customer_id = c.id
                WHERE s.service_date >= ?
                ORDER BY s.service_date DESC
            """, (thirty_days_ago,))
            recent_rows = cursor2.fetchall()
        except Exception as e:
            messagebox.showerror("Database Error", str(e))
            recent_rows = []
        finally:
            conn2.close()

        if recent_rows:
            for i, row in enumerate(recent_rows):
                display = (row[0], row[1], row[2], row[3], f"₹{row[4]:,.0f}")
                tag = "alt" if i % 2 else ""
                dash_tree.insert("", "end", values=display, tags=(tag,))
        else:
            dash_tree.insert("", "end", values=(
                "No services in last 30 days", "", "", "", ""
            ))

    def _quick_add_service(self, bike_no, name):
        popup = tk.Toplevel(self)
        popup.title(f"Add Service — {name}")
        popup.geometry("500x350")
        popup.configure(bg=BG)
        popup.resizable(False, False)

        tk.Label(popup, text=f"🔧 {name}",
                 font=("Arial", 14, "bold"),
                 bg=BG, fg=ACCENT).pack(pady=(20, 5))

        tk.Label(popup, text=f"Bike No: {bike_no}",
                 font=("Arial", 11),
                 bg=BG, fg=MUTED).pack(pady=(0, 15))

        card = tk.Frame(popup, bg=PANEL)
        card.pack(fill="x", padx=20)

        from datetime import date
        today = date.today().isoformat()

        fields = [
            ("Date *",       "date"),
            ("Work Done *",  "work"),
            ("Cost (Rs.) *", "cost"),
        ]
        entries = {}

        for i, (label, key) in enumerate(fields):
            tk.Label(card, text=label, font=("Arial", 11),
                     bg=PANEL, fg=MUTED).grid(row=i, column=0,
                     sticky="w", padx=15, pady=8)

            e = tk.Entry(card, font=("Arial", 12),
                         bg=ENTRY_BG, fg=TEXT,
                         insertbackground=TEXT,
                         relief="flat", highlightthickness=1,
                         highlightbackground=MUTED,
                         highlightcolor=ACCENT, width=25)
            e.grid(row=i, column=1, padx=10, pady=8)
            entries[key] = e

        entries["date"].insert(0, today)

        def save():
            work = entries["work"].get().strip()
            cost = entries["cost"].get().strip()
            dt   = entries["date"].get().strip()

            if not work or not cost or not dt:
                messagebox.showwarning("Missing", "সব field পূরণ করো।", parent=popup)
                return
            try:
                float(cost)
            except ValueError:
                messagebox.showerror("Error", "Cost number হতে হবে।", parent=popup)
                return

            ok, msg = db.add_service(bike_no, dt, work, cost)
            if ok:
                messagebox.showinfo("Success ✅", msg, parent=popup)
                popup.destroy()
                self.show_dashboard()
            else:
                messagebox.showerror("Error ❌", msg, parent=popup)

        tk.Button(popup, text="➕  Add Service",
                  command=save,
                  font=("Arial", 12, "bold"),
                  bg=SUCCESS, fg="white",
                  bd=0, padx=20, pady=8,
                  cursor="hand2", relief="flat"
                  ).pack(pady=20)

    # ── PAGE: Stock ───────────────────────────────────────────────────────

    def show_stock(self):
        self._clear_main()

        hdr = tk.Frame(self.main, bg=BG)
        hdr.pack(fill="x", padx=25, pady=(20, 10))
        tk.Label(hdr, text="Stock Management",
                 font=("Arial", 20, "bold"),
                 bg=BG, fg=TEXT).pack(side="left")

        card = tk.Frame(self.main, bg=PANEL)
        card.pack(fill="x", padx=25, pady=(0, 10))

        tk.Label(card, text="Add / Update Stock Item",
                 font=("Arial", 13, "bold"),
                 bg=PANEL, fg=ACCENT).grid(row=0, column=0, columnspan=4,
                 sticky="w", padx=20, pady=(15, 10))

        fields = [
            ("Item Name *",        "stock_name"),
            ("Quantity *",         "stock_qty"),
            ("Unit (Liter/PC)*",   "stock_unit"),
            ("Min Alert Level",    "stock_min"),
            ("Price/Unit (Rs.)",   "stock_price"),
        ]
        self._stock_entries = {}

        for i, (label, key) in enumerate(fields):
            col = (i % 2) * 2
            row = 1 + i // 2

            tk.Label(card, text=label, font=("Arial", 11),
                     bg=PANEL, fg=MUTED).grid(row=row, column=col,
                     sticky="w", padx=(20, 5), pady=6)
            e = tk.Entry(card, font=("Arial", 12),
                         bg=ENTRY_BG, fg=TEXT,
                         insertbackground=TEXT, relief="flat",
                         highlightthickness=1, highlightbackground=MUTED,
                         highlightcolor=ACCENT, width=20)
            e.grid(row=row, column=col + 1, padx=(0, 20), pady=6, sticky="ew")
            self._stock_entries[key] = e

        card.columnconfigure(1, weight=1)
        card.columnconfigure(3, weight=1)

        btn_row = tk.Frame(card, bg=PANEL)
        btn_row.grid(row=4, column=0, columnspan=4,
                     pady=(10, 15), padx=20, sticky="w")

        tk.Button(btn_row, text="➕  Add Item",
                  command=self._add_stock_item,
                  font=("Arial", 11, "bold"), bg=SUCCESS, fg="white",
                  bd=0, padx=14, pady=7, cursor="hand2", relief="flat"
                  ).pack(side="left", padx=(0, 8))

        tk.Button(btn_row, text="✏️  Update Quantity",
                  command=self._update_stock,
                  font=("Arial", 11, "bold"), bg=WARNING, fg="white",
                  bd=0, padx=14, pady=7, cursor="hand2", relief="flat"
                  ).pack(side="left", padx=(0, 8))

        tk.Button(btn_row, text="🗑  Delete Item",
                  command=self._delete_stock,
                  font=("Arial", 11, "bold"), bg=DANGER, fg="white",
                  bd=0, padx=14, pady=7, cursor="hand2", relief="flat"
                  ).pack(side="left", padx=(0, 8))

        tk.Button(btn_row, text="✖  Clear",
                  command=self._clear_stock_form,
                  font=("Arial", 11, "bold"), bg=MUTED, fg="white",
                  bd=0, padx=14, pady=7, cursor="hand2", relief="flat"
                  ).pack(side="left", padx=(0, 8))

        tk.Label(self.main, text="Current Stock",
                 font=("Arial", 14, "bold"),
                 bg=BG, fg=TEXT).pack(padx=25, pady=(5, 5), anchor="w")

        tree_frame = tk.Frame(self.main, bg=BG)
        tree_frame.pack(fill="both", expand=True, padx=25, pady=(0, 20))

        cols = ("Item Name", "Quantity", "Unit", "Min Level", "Price/Unit")
        self.stock_tree = ttk.Treeview(tree_frame, columns=cols,
                                        show="headings", height=12)

        widths = [200, 100, 100, 100, 120]
        for col, w in zip(cols, widths):
            self.stock_tree.heading(col, text=col)
            self.stock_tree.column(col, width=w, anchor="center")

        self.stock_tree.tag_configure("low", background="#3d1515", foreground="#ef4444")
        self.stock_tree.tag_configure("ok", background=ROW_ALT)

        self.stock_tree.bind("<<TreeviewSelect>>", self._on_stock_select)

        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.stock_tree.yview)
        self.stock_tree.configure(yscrollcommand=vsb.set)
        self.stock_tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        self._refresh_stock_table()

    def _refresh_stock_table(self):
        self.stock_tree.delete(*self.stock_tree.get_children())
        rows = db.view_stock()
        for row in rows:
            # row -> (id, item_name, quantity, unit, min_alert, price)
            is_low = row[2] <= row[4]
            tag = "low" if is_low else "ok"
            display = (row[1], row[2], row[3], row[4], f"Rs.{row[5]:,.0f}")
            self.stock_tree.insert("", "end", values=display, tags=(tag,))

    def _on_stock_select(self, event):
        sel = self.stock_tree.selection()
        if not sel:
            return
        vals = self.stock_tree.item(sel[0], "values")

        self._stock_entries["stock_name"].delete(0, tk.END)
        self._stock_entries["stock_name"].insert(0, vals[0])

        self._stock_entries["stock_qty"].delete(0, tk.END)
        self._stock_entries["stock_qty"].insert(0, vals[1])

        self._stock_entries["stock_unit"].delete(0, tk.END)
        self._stock_entries["stock_unit"].insert(0, vals[2])

        self._stock_entries["stock_min"].delete(0, tk.END)
        self._stock_entries["stock_min"].insert(0, vals[3])

        price = str(vals[4]).replace("Rs.", "").replace(",", "")
        self._stock_entries["stock_price"].delete(0, tk.END)
        self._stock_entries["stock_price"].insert(0, price)

    def _add_stock_item(self):
        name  = self._stock_entries["stock_name"].get().strip()
        qty   = self._stock_entries["stock_qty"].get().strip()
        unit  = self._stock_entries["stock_unit"].get().strip()
        min_l = self._stock_entries["stock_min"].get().strip() or "5"
        price = self._stock_entries["stock_price"].get().strip() or "0"

        if not name or not qty or not unit:
            messagebox.showwarning("Missing", "Enter Item Name, Quantity, Unit.")
            return
        try:
            float(qty)
            float(min_l)
            float(price)
        except ValueError:
            messagebox.showerror("Error", "Quantity/Min Level/Price must be numbers.")
            return

        ok, msg = db.add_stock_item(name, qty, unit, min_l, price)
        if ok:
            messagebox.showinfo("Success ✅", msg)
            self._clear_stock_form()
            self._refresh_stock_table()
        else:
            messagebox.showerror("Error ❌", msg)

    def _update_stock(self):
        name = self._stock_entries["stock_name"].get().strip()
        qty  = self._stock_entries["stock_qty"].get().strip()

        if not name or not qty:
            messagebox.showwarning("Missing", "Enter Item Name and Quantity.")
            return
        try:
            float(qty)
        except ValueError:
            messagebox.showerror("Error", "Quantity must be a number.")
            return

        ok, msg = db.update_stock_quantity(name, qty)
        if ok:
            messagebox.showinfo("Success ✅", msg)
            self._refresh_stock_table()
        else:
            messagebox.showerror("Error ❌", msg)

    def _delete_stock(self):
        name = self._stock_entries["stock_name"].get().strip()
        if not name:
            messagebox.showwarning("Missing", "Enter Item Name.")
            return

        confirm = messagebox.askyesno("Confirm Delete", f"Delete '{name}' from stock?")
        if confirm:
            ok, msg = db.delete_stock_item(name)
            if ok:
                messagebox.showinfo("Deleted ✅", msg)
                self._clear_stock_form()
                self._refresh_stock_table()
            else:
                messagebox.showerror("Error ❌", msg)

    def _clear_stock_form(self):
        for e in self._stock_entries.values():
            e.delete(0, tk.END)

    # ── PAGE: Customers ───────────────────────────────────────────────────────

    def show_customers(self):
        self._clear_main()

        hdr = tk.Frame(self.main, bg=BG)
        hdr.pack(fill="x", padx=25, pady=(20, 10))
        tk.Label(hdr, text="Customer Management", font=("Arial", 20, "bold"),
                 bg=BG, fg=TEXT).pack(side="left")

        card = tk.Frame(self.main, bg=PANEL, bd=0)
        card.pack(fill="x", padx=25, pady=(0, 10))

        tk.Label(card, text="Customer Details", font=("Arial", 13, "bold"),
                 bg=PANEL, fg=ACCENT).grid(row=0, column=0, columnspan=4,
                 sticky="w", padx=20, pady=(15, 10))

        fields = [
            ("Name *",     "name"),
            ("Phone",      "phone"),
            ("Bike No *",  "bike_no"),
            ("Current KM", "km"),
        ]
        self._cust_entries = {}
        for i, (label, key) in enumerate(fields):
            col = (i % 2) * 2
            row = 1 + i // 2

            tk.Label(card, text=label, font=("Arial", 11), bg=PANEL, fg=MUTED
                     ).grid(row=row, column=col, sticky="w", padx=(20, 5), pady=6)

            e = tk.Entry(card, font=("Arial", 12), bg=ENTRY_BG, fg=TEXT,
                         insertbackground=TEXT, relief="flat",
                         highlightthickness=1, highlightbackground=MUTED,
                         highlightcolor=ACCENT, width=22)
            e.grid(row=row, column=col + 1, padx=(0, 20), pady=6, sticky="ew")
            self._cust_entries[key] = e

        card.columnconfigure(1, weight=1)
        card.columnconfigure(3, weight=1)

        btn_row = tk.Frame(card, bg=PANEL)
        btn_row.grid(row=3, column=0, columnspan=4, pady=(10, 15), padx=20, sticky="w")

        btn_specs = [
            ("➕  Add",     SUCCESS, self._add_customer),
            ("🔍  Search",  ACCENT2, self._search_customer),
            ("✏️  Update",   WARNING, self._update_customer),
            ("🗑  Delete",   DANGER,  self._delete_customer),
            ("🤖  Predict",  ACCENT,  self._predict_service),
            ("✖  Clear",    MUTED,   self._clear_customer_form),
        ]
        for text, color, cmd in btn_specs:
            tk.Button(btn_row, text=text, command=cmd,
                      font=("Arial", 11, "bold"), bg=color, fg="white",
                      activebackground=color, activeforeground="white",
                      bd=0, padx=14, pady=7, cursor="hand2", relief="flat"
                      ).pack(side="left", padx=(0, 8))

        sbar = tk.Frame(self.main, bg=BG)
        sbar.pack(fill="x", padx=25, pady=(0, 6))
        tk.Label(sbar, text="Search by Name:", font=("Arial", 11),
                 bg=BG, fg=MUTED).pack(side="left")
        self._search_var = tk.StringVar()
        self._search_var.trace("w", lambda *a: self._live_search())
        se = tk.Entry(sbar, textvariable=self._search_var, font=("Arial", 12),
                      bg=ENTRY_BG, fg=TEXT, insertbackground=TEXT,
                      relief="flat", highlightthickness=1,
                      highlightbackground=MUTED, highlightcolor=ACCENT, width=28)
        se.pack(side="left", padx=8)

        tree_frame = tk.Frame(self.main, bg=BG)
        tree_frame.pack(fill="both", expand=True, padx=25, pady=(0, 20))

        cols = ("ID", "Name", "Phone", "Bike No", "Current KM")
        self.cust_tree = ttk.Treeview(tree_frame, columns=cols, show="headings", height=14)

        widths = [50, 200, 130, 130, 110]
        for col, w in zip(cols, widths):
            self.cust_tree.heading(col, text=col)
            self.cust_tree.column(col, width=w, anchor="center")

        self.cust_tree.tag_configure("alt", background=ROW_ALT)
        self.cust_tree.bind("<<TreeviewSelect>>", self._on_cust_select)

        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.cust_tree.yview)
        self.cust_tree.configure(yscrollcommand=vsb.set)

        self.cust_tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        self._refresh_customers()

    def _predict_service(self):
        bike_no = self._cust_entries["bike_no"].get().strip()
        if not bike_no:
            messagebox.showwarning("Input Needed", "Enter Bike No or select a row.")
            return
        prediction = db.get_service_prediction(bike_no)
        messagebox.showinfo(f"🤖 Service Prediction — {bike_no}", prediction)

    def _refresh_customers(self, rows=None):
        self.cust_tree.delete(*self.cust_tree.get_children())
        data = rows if rows is not None else db.view_customers()
        for i, row in enumerate(data):
            tag = "alt" if i % 2 else ""
            self.cust_tree.insert("", "end", values=row, tags=(tag,))

    def _live_search(self):
        q = self._search_var.get().strip()
        if q:
            self._refresh_customers(db.search_customers_by_name(q))
        else:
            self._refresh_customers()

    def _on_cust_select(self, event):
        sel = self.cust_tree.selection()
        if not sel:
            return
        vals = self.cust_tree.item(sel[0], "values")
        keys = ["name", "phone", "bike_no", "km"]
        data = [vals[1], vals[2], vals[3], vals[4]]
        for key, val in zip(keys, data):
            e = self._cust_entries[key]
            e.delete(0, tk.END)
            e.insert(0, val)

    def _get_cust_fields(self):
        return (
            self._cust_entries["name"].get().strip(),
            self._cust_entries["phone"].get().strip(),
            self._cust_entries["bike_no"].get().strip(),
            self._cust_entries["km"].get().strip() or 0,
        )

    def _add_customer(self):
        name, phone, bike_no, km = self._get_cust_fields()
        ok, msg = db.add_customer(name, phone, bike_no, km)
        if ok:
            messagebox.showinfo("Success ✅", msg)
            self._clear_customer_form()
            self._refresh_customers()
        else:
            messagebox.showerror("Error ❌", msg)

    def _search_customer(self):
        bike_no = self._cust_entries["bike_no"].get().strip()
        if not bike_no:
            messagebox.showwarning("Input Needed", "Enter a Bike No to search.")
            return
        row = db.search_customer(bike_no)
        if row:
            self._refresh_customers([row])
            keys = ["name", "phone", "bike_no", "km"]
            for key, val in zip(keys, [row[1], row[2], row[3], row[4]]):
                e = self._cust_entries[key]
                e.delete(0, tk.END)
                e.insert(0, val)
        else:
            messagebox.showinfo("Not Found", f"No customer with Bike No '{bike_no}'.")

    def _update_customer(self):
        name, phone, bike_no, km = self._get_cust_fields()
        if not bike_no:
            messagebox.showwarning("Input Needed", "Select or enter a customer first.")
            return
        ok, msg = db.update_customer(bike_no, name, phone, km)
        if ok:
            messagebox.showinfo("Success ✅", msg)
            self._refresh_customers()
        else:
            messagebox.showerror("Error ❌", msg)

    def _delete_customer(self):
        bike_no = self._cust_entries["bike_no"].get().strip()
        if not bike_no:
            messagebox.showwarning("Input Needed", "Select or enter a Bike No to delete.")
            return
        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Delete customer with Bike No '{bike_no}'?\nThis cannot be undone.")
        if confirm:
            ok, msg = db.delete_customer(bike_no)
            if ok:
                messagebox.showinfo("Deleted ✅", msg)
                self._clear_customer_form()
                self._refresh_customers()
            else:
                messagebox.showerror("Error ❌", msg)

    def _clear_customer_form(self):
        for e in self._cust_entries.values():
            e.delete(0, tk.END)

    # ── PAGE: Services ────────────────────────────────────────────────────────

    def show_services(self):
        self._clear_main()

        hdr = tk.Frame(self.main, bg=BG)
        hdr.pack(fill="x", padx=25, pady=(20, 10))
        tk.Label(hdr, text="Service Management", font=("Arial", 20, "bold"),
                 bg=BG, fg=TEXT).pack(side="left")

        card = tk.Frame(self.main, bg=PANEL)
        card.pack(fill="x", padx=25, pady=(0, 10))

        tk.Label(card, text="New Service Entry", font=("Arial", 13, "bold"),
                 bg=PANEL, fg=ACCENT).grid(row=0, column=0, columnspan=4,
                 sticky="w", padx=20, pady=(15, 10))

        svc_fields = [
            ("Bike No *",           "svc_bike"),
            ("Date (YYYY-MM-DD)*",  "svc_date"),
            ("Work Done *",         "svc_work"),
            ("Cost (₹) *",          "svc_cost"),
        ]
        self._svc_entries = {}
        for i, (label, key) in enumerate(svc_fields):
            col = (i % 2) * 2
            row = 1 + i // 2
            tk.Label(card, text=label, font=("Arial", 11), bg=PANEL, fg=MUTED
                     ).grid(row=row, column=col, sticky="w", padx=(20, 5), pady=6)
            e = tk.Entry(card, font=("Arial", 12), bg=ENTRY_BG, fg=TEXT,
                         insertbackground=TEXT, relief="flat",
                         highlightthickness=1, highlightbackground=MUTED,
                         highlightcolor=ACCENT, width=22)
            e.grid(row=row, column=col + 1, padx=(0, 20), pady=6, sticky="ew")
            self._svc_entries[key] = e

        # ── Stock Selection ──
        tk.Label(card, text="Stock Item Used", font=("Arial", 11),
                 bg=PANEL, fg=MUTED).grid(row=3, column=0,
                 sticky="w", padx=(20, 5), pady=6)

        stock_choices = [row[1] for row in db.view_stock()]
        stock_choices.insert(0, STOCK_NONE)

        self._stock_var = tk.StringVar(value=STOCK_NONE)
        stock_dropdown = ttk.Combobox(card, textvariable=self._stock_var,
                                      values=stock_choices, font=("Arial", 11),
                                      state="readonly", width=20)
        stock_dropdown.grid(row=3, column=1, padx=(0, 20), pady=6, sticky="ew")
        stock_dropdown.bind("<<ComboboxSelected>>", self._calculate_cost)

        tk.Label(card, text="Qty Used", font=("Arial", 11),
                 bg=PANEL, fg=MUTED).grid(row=3, column=2, sticky="w", padx=(20, 5), pady=6)

        self._stock_qty_entry = tk.Entry(card, font=("Arial", 12),
                                         bg=ENTRY_BG, fg=TEXT,
                                         insertbackground=TEXT, relief="flat",
                                         highlightthickness=1, highlightbackground=MUTED,
                                         highlightcolor=ACCENT, width=22)
        self._stock_qty_entry.grid(row=3, column=3, padx=(0, 20), pady=6, sticky="ew")
        self._stock_qty_entry.bind("<KeyRelease>", self._calculate_cost)

        card.columnconfigure(1, weight=1)
        card.columnconfigure(3, weight=1)

        from datetime import date
        self._svc_entries["svc_date"].insert(0, date.today().isoformat())

        btn_row = tk.Frame(card, bg=PANEL)
        btn_row.grid(row=4, column=0, columnspan=4, pady=(10, 15), padx=20, sticky="w")

        tk.Button(btn_row, text="➕ Add Service", command=self._add_service,
                  font=("Arial", 11, "bold"), bg=SUCCESS, fg="white",
                  bd=0, padx=14, pady=7, cursor="hand2", relief="flat"
                  ).pack(side="left", padx=(0, 8))

        tk.Button(btn_row, text="✏️ Update Service",
                  command=self._update_service,
                  font=("Arial", 11, "bold"), bg=WARNING, fg="white",
                  bd=0, padx=14, pady=7, cursor="hand2", relief="flat"
                  ).pack(side="left", padx=(0, 8))

        tk.Button(btn_row, text="🗑  Delete Service",
                  command=self._delete_service,
                  font=("Arial", 11, "bold"), bg=DANGER, fg="white",
                  bd=0, padx=14, pady=7, cursor="hand2", relief="flat"
                  ).pack(side="left", padx=(0, 8))

        tk.Button(btn_row, text="🔍  View History", command=self._view_history,
                  font=("Arial", 11, "bold"), bg=ACCENT2, fg="white",
                  bd=0, padx=14, pady=7, cursor="hand2", relief="flat"
                  ).pack(side="left", padx=(0, 8))

        tk.Button(btn_row, text="📋  All Records", command=self._view_all_services,
                  font=("Arial", 11, "bold"), bg=WARNING, fg="white",
                  bd=0, padx=14, pady=7, cursor="hand2", relief="flat"
                  ).pack(side="left", padx=(0, 8))

        tk.Button(btn_row, text="🧾  Invoice",
                  command=self._generate_invoice,
                  font=("Arial", 11, "bold"), bg=ACCENT, fg="white",
                  bd=0, padx=14, pady=7, cursor="hand2", relief="flat"
                  ).pack(side="left", padx=(0, 8))

        tree_frame = tk.Frame(self.main, bg=BG)
        tree_frame.pack(fill="both", expand=True, padx=25, pady=(0, 20))

        cols = ("ID", "Customer", "Bike No", "Date", "Work Done", "Cost (₹)", "Status")
        self.svc_tree = ttk.Treeview(tree_frame, columns=cols, show="headings", height=13)

        widths = [50, 150, 100, 100, 220, 90, 90]
        for col, w in zip(cols, widths):
            self.svc_tree.heading(col, text=col)
            self.svc_tree.column(col, width=w, anchor="center")
        self.svc_tree.tag_configure("alt", background=ROW_ALT)
        self.svc_tree.tag_configure("paid", background="#0f2d1a", foreground="#22c55e")
        self.svc_tree.tag_configure("unpaid", background="#3d1515", foreground="#ef4444")

        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.svc_tree.yview)
        self.svc_tree.configure(yscrollcommand=vsb.set)
        self.svc_tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")
        self.svc_tree.bind("<<TreeviewSelect>>", self._on_svc_select)

        self._view_all_services()

    def _add_service(self):
        bike = self._svc_entries["svc_bike"].get().strip()
        date = self._svc_entries["svc_date"].get().strip()
        work = self._svc_entries["svc_work"].get().strip()
        cost = self._svc_entries["svc_cost"].get().strip()

        stock_item = self._stock_var.get()
        stock_qty = self._stock_qty_entry.get().strip()

        if not all([bike, date, work, cost]):
            messagebox.showwarning("Missing Fields", "All fields are required.")
            return
        try:
            float(cost)
        except ValueError:
            messagebox.showerror("Invalid Cost", "Cost must be a number.")
            return

        if stock_item != STOCK_NONE:
            if not stock_qty:
                messagebox.showwarning("Missing", "Enter Stock Quantity.")
                return
            try:
                float(stock_qty)
            except ValueError:
                messagebox.showerror("Error", "Stock Quantity must be a number.")
                return
        else:
            stock_item = None
            stock_qty = 0

        ok, msg = db.add_service(bike, date, work, cost, stock_item, stock_qty)
        if ok:
            messagebox.showinfo("Success ✅", msg)
            for key in ["svc_bike", "svc_work", "svc_cost"]:
                self._svc_entries[key].delete(0, tk.END)
            self._stock_var.set(STOCK_NONE)
            self._stock_qty_entry.delete(0, tk.END)
            self._view_all_services()
        else:
            messagebox.showerror("Error ❌", msg)

    def _view_history(self):
        bike = self._svc_entries["svc_bike"].get().strip()
        if not bike:
            messagebox.showwarning("Input Needed", "Enter a Bike No to view history.")
            return
        rows = db.view_service_history(bike)
        self.svc_tree.delete(*self.svc_tree.get_children())
        if not rows:
            messagebox.showinfo("No Records", f"No service history for Bike No '{bike}'.")
            return
        for i, row in enumerate(rows):
            display = (i + 1, row[4], row[3], row[0], row[1], f"₹{row[2]:,.0f}", "")
            tag = "alt" if i % 2 else ""
            self.svc_tree.insert("", "end", values=display, tags=(tag,))

    def _view_all_services(self):
        rows = db.view_all_services()

        self.svc_tree.delete(*self.svc_tree.get_children())
        self._svc_full_data = {}

        for row in rows:
            # row -> (id, name, bike_no, date, work, cost, paid, stock_item, stock_qty)
            svc_id, name, bike_no, sdate, work, cost, paid, stock_item, stock_qty = row
            status = "✅ Paid" if paid else "❌ Due"
            display = (svc_id, name, bike_no, sdate, work, f"₹{cost:,.0f}", status)
            tag = "paid" if paid else "unpaid"
            self.svc_tree.insert("", "end", values=display, tags=(tag,))

            self._svc_full_data[str(svc_id)] = {
                "stock_item": stock_item,
                "stock_qty": stock_qty
            }

    def _on_svc_select(self, event):
        sel = self.svc_tree.selection()
        if not sel:
            return
        vals = self.svc_tree.item(sel[0], "values")

        self._selected_svc_id = vals[0]

        self._svc_entries["svc_bike"].delete(0, tk.END)
        self._svc_entries["svc_bike"].insert(0, vals[2])

        self._svc_entries["svc_date"].delete(0, tk.END)
        self._svc_entries["svc_date"].insert(0, vals[3])

        self._svc_entries["svc_work"].delete(0, tk.END)
        self._svc_entries["svc_work"].insert(0, vals[4])

        cost = vals[5].replace("₹", "").replace(",", "").strip()
        self._svc_entries["svc_cost"].delete(0, tk.END)
        self._svc_entries["svc_cost"].insert(0, cost)

        # ── Stock Item ও Qty বসাও (যদি save করা থাকে) ──
        svc_id = str(vals[0])
        if hasattr(self, "_svc_full_data") and svc_id in self._svc_full_data:
            stock_data = self._svc_full_data[svc_id]
            stock_item = stock_data["stock_item"] or STOCK_NONE
            stock_qty  = stock_data["stock_qty"] or ""

            self._stock_var.set(stock_item)
            self._stock_qty_entry.delete(0, tk.END)
            if stock_qty:
                self._stock_qty_entry.insert(0, str(stock_qty))

    def _update_service(self):
        if not hasattr(self, "_selected_svc_id") or not self._selected_svc_id:
            messagebox.showwarning("Input Needed", "Select a row in the table first.")
            return
        date = self._svc_entries["svc_date"].get().strip()
        work = self._svc_entries["svc_work"].get().strip()
        cost = self._svc_entries["svc_cost"].get().strip()

        if not all([date, work, cost]):
            messagebox.showwarning("Missing", "All fields are required.")
            return
        try:
            float(cost)
        except ValueError:
            messagebox.showerror("Error", "Cost must be a number.")
            return

        ok, msg = db.update_service(self._selected_svc_id, date, work, cost)

        if ok:
            messagebox.showinfo("Success ✅", msg)
            self._selected_svc_id = None
            self._view_all_services()
        else:
            messagebox.showerror("Error ❌", msg)

    def _delete_service(self):
        if not hasattr(self, "_selected_svc_id") or not self._selected_svc_id:
            messagebox.showwarning("Input Needed", "Select a row in the table first.")
            return
        confirm = messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this record?")
        if confirm:
            ok, msg = db.delete_service(self._selected_svc_id)
            if ok:
                messagebox.showinfo("Deleted ✅", msg)
                self._selected_svc_id = None
                self._view_all_services()
            else:
                messagebox.showerror("Error ❌", msg)

    def _calculate_cost(self, event=None):
        stock_item = self._stock_var.get()
        qty = self._stock_qty_entry.get().strip()

        if stock_item == STOCK_NONE or not qty:
            return

        try:
            qty = float(qty)
        except ValueError:
            return

        stock_rows = db.view_stock()
        for row in stock_rows:
            # row -> (id, item_name, quantity, unit, min_alert, price)
            if row[1] == stock_item:
                price_per_unit = row[5]
                total_cost = price_per_unit * qty

                self._svc_entries["svc_cost"].delete(0, tk.END)
                self._svc_entries["svc_cost"].insert(0, f"{total_cost:.0f}")
                break

    def open_ai_chat(self):
        from ai_chat import AIChatWindow

        if hasattr(self, "_chat_window") and self._chat_window.winfo_exists():
            self._chat_window.lift()
            self._chat_window.focus()
            return
        self._chat_window = AIChatWindow(self)

    # ── PAGE: Due Payment ───────────────────────────────────────────────────

    def show_due_payment(self):
        self._clear_main()

        hdr = tk.Frame(self.main, bg=BG)
        hdr.pack(fill="x", padx=25, pady=(20, 10))
        tk.Label(hdr, text="Due Payment Management",
                 font=("Arial", 20, "bold"),
                 bg=BG, fg=TEXT).pack(side="left")

        card = tk.Frame(self.main, bg=PANEL)
        card.pack(fill="x", padx=25, pady=(0, 10))

        tk.Label(card, text="Receive Payment",
                 font=("Arial", 13, "bold"),
                 bg=PANEL, fg=ACCENT).grid(row=0, column=0, columnspan=4,
                 sticky="w", padx=20, pady=(15, 10))

        fields = [
            ("Bike No *",     "due_bike"),
            ("Amount (Rs.)*", "due_amount"),
            ("Notes",         "due_notes"),
        ]
        self._due_entries = {}

        for i, (label, key) in enumerate(fields):
            tk.Label(card, text=label, font=("Arial", 11),
                     bg=PANEL, fg=MUTED).grid(row=1, column=i * 2,
                     sticky="w", padx=(20, 5), pady=6)
            e = tk.Entry(card, font=("Arial", 12),
                         bg=ENTRY_BG, fg=TEXT,
                         insertbackground=TEXT, relief="flat",
                         highlightthickness=1,
                         highlightbackground=MUTED,
                         highlightcolor=ACCENT, width=18)

            e.grid(row=1, column=i * 2 + 1,
                   padx=(0, 15), pady=6, sticky="ew")
            self._due_entries[key] = e

        card.columnconfigure(1, weight=1)
        card.columnconfigure(3, weight=1)
        card.columnconfigure(5, weight=1)

        btn_row = tk.Frame(card, bg=PANEL)
        btn_row.grid(row=2, column=0, columnspan=6,
                     pady=(10, 15), padx=20, sticky="w")
        tk.Button(btn_row, text="💰 Receive Payment",
                  command=self._receive_payment,
                  font=("Arial", 11, "bold"),
                  bg=SUCCESS, fg="white",
                  bd=0, padx=14, pady=7,
                  cursor="hand2", relief="flat").pack(side="left", padx=(0, 8))
        tk.Button(btn_row, text="🔍 Check Due",
                  command=self._check_due,
                  font=("Arial", 11, "bold"),
                  bg=ACCENT2, fg="white", bd=0, padx=14, pady=7,
                  cursor="hand2", relief="flat").pack(side="left", padx=(0, 8))
        tk.Button(btn_row, text="✖  Clear",
                  command=self._clear_due_form,
                  font=("Arial", 11, "bold"),
                  bg=MUTED, fg="white",
                  bd=0, padx=14, pady=7,
                  cursor="hand2", relief="flat").pack(side="left", padx=(0, 8))

        self._due_label = tk.Label(self.main, text="",
                                    font=("Arial", 13, "bold"),
                                    bg=BG, fg=DANGER)
        self._due_label.pack(padx=25, anchor="w", pady=(0, 5))

        tk.Label(self.main, text="All Due Payments",
                 font=("Arial", 14, "bold"),
                 bg=BG, fg=TEXT).pack(padx=25, pady=(5, 5), anchor="w")

        tree_frame = tk.Frame(self.main, bg=BG)
        tree_frame.pack(fill="both", expand=True, padx=25, pady=(0, 20))

        cols = ("Name", "Phone", "Bike No", "Pending Services", "Total Due")
        self.due_tree = ttk.Treeview(tree_frame, columns=cols,
                                      show="headings", height=12)

        widths = [160, 120, 120, 140, 120]
        for col, w in zip(cols, widths):
            self.due_tree.heading(col, text=col)
            self.due_tree.column(col, width=w, anchor="center")

        self.due_tree.tag_configure("due", background="#3d1515", foreground="#ef4444")
        self.due_tree.tag_configure("alt", background=ROW_ALT)

        self.due_tree.bind("<<TreeviewSelect>>", self._on_due_select)

        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.due_tree.yview)
        self.due_tree.configure(yscrollcommand=vsb.set)
        self.due_tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        self._refresh_due_table()

    def _refresh_due_table(self):
        self.due_tree.delete(*self.due_tree.get_children())
        rows = db.get_all_dues()
        for row in rows:
            # row -> (name, phone, bike_no, total_due, pending_services)
            display = (row[0], row[1], row[2], f"{row[4]}", f"Rs.{row[3]:,.0f}")
            self.due_tree.insert("", "end", values=display, tags=("due",))

    def _on_due_select(self, event):
        sel = self.due_tree.selection()
        if not sel:
            return

        vals = self.due_tree.item(sel[0], "values")
        bike_no = vals[2]

        self._due_entries["due_bike"].delete(0, tk.END)
        self._due_entries["due_bike"].insert(0, bike_no)

        due = db.get_due_amount(bike_no)
        self._due_label.config(
            text=f"⚠ {vals[0]} এর Total Due: Rs.{due:,.0f}",
            fg=DANGER
        )

    def _check_due(self):
        bike = self._due_entries["due_bike"].get().strip()
        if not bike:
            messagebox.showwarning("Input Needed", "Enter Bike No.")
            return
        due = db.get_due_amount(bike)
        customer = db.search_customer(bike)

        if not customer:
            messagebox.showerror("Not Found", f"'{bike}' not found.")
            return
        if due > 0:
            self._due_label.config(
                text=f"⚠ {customer[1]} এর Total Due: Rs.{due:,.0f}",
                fg=DANGER
            )
        else:
            self._due_label.config(
                text=f"✅ {customer[1]} এর কোনো due নেই।",
                fg=SUCCESS
            )

    def _receive_payment(self):
        bike = self._due_entries["due_bike"].get().strip()
        amount = self._due_entries["due_amount"].get().strip()
        notes = self._due_entries["due_notes"].get().strip()

        if not bike or not amount:
            messagebox.showwarning("Missing", "Enter Bike Number and Amount.")
            return
        try:
            amount = float(amount)
        except ValueError:
            messagebox.showerror("Error", "Amount must be a number!")
            return

        if amount <= 0:
            messagebox.showerror("Error", "Amount must be greater than 0.")
            return

        ok, msg = db.add_payment(bike, amount, notes)
        if ok:
            messagebox.showinfo("Success ✅", msg)
            self._clear_due_form()
            self._refresh_due_table()
            self._due_label.config(text="")
        else:
            messagebox.showerror("Error ❌", msg)

    def _clear_due_form(self):
        for e in self._due_entries.values():
            e.delete(0, tk.END)
        self._due_label.config(text="")
        self._refresh_due_table()

    def _generate_invoice(self):
        bike = self._svc_entries["svc_bike"].get().strip()
        if not bike:
            messagebox.showwarning("Input Needed", "Bike No দাও।")
            return

        customer = db.search_customer(bike)
        if not customer:
            messagebox.showerror("Not Found", f"'{bike}' নামে কোন customer নেই।")
            return

        services = db.view_service_history(bike)
        if not services:
            messagebox.showinfo("No Records", "এই bike এর কোন service নেই।")
            return

        try:
            from invoice import generate_invoice
            filename = f"invoice_{bike}.pdf"
            path = generate_invoice(customer, services, filename)

            import os
            os.startfile(path)

            messagebox.showinfo("Success ✅", f"Invoice saved:\n{filename}")
        except Exception as e:
            messagebox.showerror("Error ❌", f"Invoice তৈরি করতে সমস্যা: {e}")


# ── Entry point ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app = BikeServiceApp()
    app.mainloop()