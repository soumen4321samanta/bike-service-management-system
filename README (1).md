# 🔧 BikeServ — Bike Service Management System

A professional desktop application for managing a bike service garage — built entirely with **Python, Tkinter, and SQLite**. Designed to handle real-world garage operations: customer records, service history, stock inventory, due payments, invoicing, and even an AI-powered assistant.

![Python](https://img.shields.io/badge/Python-3.10-blue)
![Tkinter](https://img.shields.io/badge/GUI-Tkinter-orange)
![SQLite](https://img.shields.io/badge/Database-SQLite-green)
![Status](https://img.shields.io/badge/Status-Complete-success)

---

## ✨ Features

### 🔐 Authentication
- Simple login system to secure access to the application.

### 🏠 Dashboard
- Live stats: total customers, total services, total income, today's income/services, and total dues.
- **Low Stock Alerts** — automatically flags stock items running below threshold.
- **Service Overdue Reminders** — flags bikes that haven't been serviced in 30+ days, with one-click "Add Service" from the alert itself.
- Recent services (last 30 days) at a glance.

### 👥 Customer Management
- Full CRUD: Add, Search, Update, Delete customers.
- Live search-as-you-type by name.
- Click a row to auto-fill the form for quick edits.

### 🔧 Service Management
- Add, update, delete, and view service records per bike.
- **Stock Integration** — select a stock item used during a service (e.g., Engine Oil), and:
  - Cost is **auto-calculated** from the stock item's price × quantity.
  - Stock quantity is **automatically reduced**.
- Paid / Due status tracking per service.
- **PDF Invoice Generator** — generates a downloadable invoice for any bike's service history.

### 💰 Due Payment Tracking
- View all customers with pending dues.
- Record partial or full payments — oldest unpaid services are settled first (FIFO).
- Automatic due recalculation.

### 📦 Stock Management
- Track parts inventory (Engine Oil, Brake Pads, Spark Plugs, etc.) with quantity, unit, and price.
- Automatic low-stock alerts based on a configurable minimum threshold.

### 🤖 AI Assistant
- Built-in chat assistant (powered by a third-party LLM API) for quick mechanic Q&A — service intervals, common issues, and maintenance tips.
- **Smart Service Prediction** — analyzes a bike's service history and suggests what's likely due next (oil change, brake check, battery check, etc.) using rule-based heuristics.

### 🧾 Invoicing
- Clean, branded PDF invoices generated per customer/bike using ReportLab.

---

## 🛠️ Tech Stack

| Layer       | Technology              |
|-------------|--------------------------|
| GUI         | Python `tkinter` + `ttk` |
| Database    | SQLite3                 |
| PDF Export  | ReportLab                |
| AI Chat     | LLM API (chat completions) |
| Packaging   | PyInstaller (`.exe`)     |

---

## 📂 Project Structure

```
bike_service_system/
│
├── login.py          # Entry point — login screen
├── gui.py            # Main application window & all pages (Dashboard, Customers, Services, Stock, Due Payment)
├── customer.py        # Database access layer — all business logic
├── database.py        # Database schema & initialization
├── invoice.py          # PDF invoice generation
├── ai_chat.py          # AI chat assistant window
├── bike.db             # SQLite database (auto-created on first run)
└── README.md
```

---

## 🚀 Getting Started

### 1. Clone the repository
```bash
git clone https://github.com/your-username/bike-service-management-system.git
cd bike-service-management-system
```

### 2. Install dependencies
```bash
python -m pip install -r requirements.txt
```

### 3. Set up your AI API key (optional — only needed for AI Chat)
This project uses a third-party LLM API for the AI chat assistant. The API key is **not included** in this repo for security reasons.

Create a file named `config.py` in the project root:
```python
API_KEY = "your_api_key_here"
```

`config.py` is already excluded via `.gitignore`, so your key stays private.

### 4. Run the application
```bash
python login.py
```

**Default login credentials:**
```
Username: admin
Password: 1234
```

---

## 📦 Build a Standalone .exe (Windows)

```bash
python -m pip install pyinstaller
python -m PyInstaller --onefile --windowed --name BikeServ --exclude-module rich login.py
```

The executable will be available in the `dist/` folder — no Python installation required to run it.

---

## 🖼️ Screenshots

> _Add your screenshots here — Dashboard, Customer page, Service page, Stock page, AI Chat, Invoice PDF._

---

## 🎯 What This Project Demonstrates

- Clean separation of concerns (GUI / Database / Business Logic)
- Real-world domain modeling (customers, services, payments, inventory)
- SQLite schema design with foreign keys and safe migrations
- Defensive programming — input validation, error handling, connection management
- Practical AI integration (rule-based prediction + LLM-powered chat)
- Packaging a Python desktop app into a distributable `.exe`

---

## 📄 License

This project is open for learning and personal use. Feel free to fork and build upon it.

---

## 🙋 Author

Built as a hands-on learning project — going from a console-based CRUD app to a full-featured, professional garage management system.
