# Gigglade Business Suite v2.0 💼

**Gigglade Business Suite v2.0** is a complete, production-ready, modular Business ERP and Accounting application engineered with Python, Streamlit, and SQLite. It combines the clean design aesthetics of modern accounting suites like Zoho Books and Vyapar with powerful invoicing, inventory control, expense tracking, tax reporting, and executive analytics.

---

## 🚀 Key Features

- **📊 Executive Dashboard**: Real-time financial KPI cards (Total Revenue, Paid/Pending breakdown, Operational Expenses, Net Profit) and interactive Plotly visualization charts.
- **📄 Sales Invoicing Engine**: Dynamic multi-line tax invoicing with automatic GST split calculation (CGST+SGST for intra-state vs IGST for inter-state), discount handling, stock deduction, and status tracking.
- **⬇️ Professional PDF Invoice Generator**: Auto-generates clean A4 PDF invoices complete with company logos, GST details, custom billing addresses, UPI payment QR codes, and digital signatures.
- **👥 Customer Directory Management**: Full ledger and customer relationship management with real-time field validation (Phone, Email, GSTIN).
- **📦 Product & Inventory Catalog**: Item catalog with SKU, HSN codes, barcode support, automated stock alerts (In Stock, Low Stock, Out of Stock), and image uploads.
- **💸 Expense & Operational Cost Tracker**: Expense logging with category management, vendor receipts upload, monthly budget alert thresholds, and CSV exports.
- **📈 Comprehensive Financial Reports**: Exportable audit reports for Sales, Expenses, Net P&L statements, GSTR-1 formatted tax reports, Customer ledgers, and Inventory reports.
- **🔍 Global Unified Search**: Fast cross-module search across Customers, Products, Invoices, and Expenses from a single unified query interface.
- **⚙️ Settings & Database Maintenance**: Configure system-wide parameters, customize default invoicing terms, and perform 1-click SQLite database snapshots and restores.

---

## 🛠️ Technology Stack

- **Frontend / UI**: Streamlit with custom White Zoho Books CSS design system
- **Backend Core**: Python 3.9+
- **Database**: SQLite3 (`database/business.db`)
- **Data Analytics & Visualization**: Pandas, Plotly Express, Matplotlib
- **PDF & QR Engine**: FPDF2, QRCode, Pillow

---

## 📁 Project Directory Structure

```text
Gigglade_Business_Suite/
├── app.py                  # Main Streamlit application entry point
├── database.py             # SQLite schema initialization and CRUD operations
├── dashboard.py            # Executive KPI dashboard and Plotly charts
├── company.py              # Business profile, logo, and digital signature setup
├── customer.py             # Customer directory CRUD and ledger balances
├── product.py              # Product inventory catalog and stock tracking
├── invoice.py              # Invoicing module with multi-line calculation
├── pdf_generator.py        # A4 PDF invoice generator with UPI QR code
├── expense.py              # Operational expense logging and budget limits
├── reports.py              # Financial reporting engine (CSV/PDF exports)
├── settings.py             # System settings, policies, and DB backup/restore
├── utils.py                # Regex validation and currency/date formatters
├── requirements.txt        # Python dependency specifications
├── README.md               # Application documentation
│
├── database/               # Local database storage
│   └── business.db
│
└── uploads/                # Media uploads and generated exports
    ├── logos/
    ├── products/
    ├── receipts/
    ├── signatures/
    ├── invoices/
    └── exports/
```

---

## ⚡ Installation & Setup Instructions

### 1. Prerequisites
Ensure you have **Python 3.9+** installed on your operating system.

### 2. Install Required Dependencies
Open your shell/terminal in the project directory and execute:
```bash
pip install -r requirements.txt
```

---

## ▶️ How to Launch the Application

Run the following command to start the live web application:

```bash
streamlit run app.py
```

The application will automatically open in your default browser at `http://localhost:8501`.

---

## ⚖️ License & Credits

Developed by **Gigglade ERP Solutions** © 2026. Built with Python and Streamlit.
