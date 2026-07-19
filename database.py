import sqlite3
import os
from datetime import datetime

# Database and Folder Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_DIR = os.path.join(BASE_DIR, "database")
DB_PATH = os.path.join(DB_DIR, "business.db")

UPLOADS_DIR = os.path.join(BASE_DIR, "uploads")
LOGOS_DIR = os.path.join(UPLOADS_DIR, "logos")
SIGNATURES_DIR = os.path.join(UPLOADS_DIR, "signatures")
PRODUCTS_DIR = os.path.join(UPLOADS_DIR, "products")
RECEIPTS_DIR = os.path.join(UPLOADS_DIR, "receipts")
INVOICES_DIR = os.path.join(UPLOADS_DIR, "invoices")
EXPORTS_DIR = os.path.join(UPLOADS_DIR, "exports")

def ensure_directories_exist():
    """Ensure all required database and upload directories exist."""
    directories = [
        DB_DIR, UPLOADS_DIR, LOGOS_DIR, SIGNATURES_DIR,
        PRODUCTS_DIR, RECEIPTS_DIR, INVOICES_DIR, EXPORTS_DIR
    ]
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory, exist_ok=True)

def get_connection():
    """Establish and return a SQLite database connection with row factory."""
    ensure_directories_exist()
    conn = sqlite3.connect(DB_PATH, timeout=30, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize SQLite database and create all required tables."""
    ensure_directories_exist()
    conn = get_connection()
    cursor = conn.cursor()

    # 1. Company Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS company (
        id INTEGER PRIMARY KEY DEFAULT 1,
        name TEXT NOT NULL DEFAULT 'My Company',
        owner TEXT DEFAULT '',
        gst_number TEXT DEFAULT '',
        pan_number TEXT DEFAULT '',
        phone TEXT DEFAULT '',
        email TEXT DEFAULT '',
        website TEXT DEFAULT '',
        address TEXT DEFAULT '',
        state TEXT DEFAULT '',
        country TEXT DEFAULT 'India',
        pincode TEXT DEFAULT '',
        logo_path TEXT DEFAULT '',
        signature_path TEXT DEFAULT '',
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        updated_at TEXT DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # Check if default company record exists
    cursor.execute("SELECT COUNT(*) FROM company")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO company (id, name) VALUES (1, 'Gigglade Enterprises')")

    # 2. Customers Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS customers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_id TEXT UNIQUE NOT NULL,
        name TEXT NOT NULL,
        phone TEXT DEFAULT '',
        email TEXT DEFAULT '',
        gst_number TEXT DEFAULT '',
        address TEXT DEFAULT '',
        state TEXT DEFAULT '',
        country TEXT DEFAULT 'India',
        pincode TEXT DEFAULT '',
        outstanding_balance REAL DEFAULT 0.0,
        notes TEXT DEFAULT '',
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 3. Products Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id TEXT UNIQUE NOT NULL,
        name TEXT NOT NULL,
        category TEXT DEFAULT 'General',
        description TEXT DEFAULT '',
        price REAL DEFAULT 0.0,
        cost_price REAL DEFAULT 0.0,
        stock INTEGER DEFAULT 0,
        min_stock INTEGER DEFAULT 5,
        sku TEXT DEFAULT '',
        barcode TEXT DEFAULT '',
        hsn_code TEXT DEFAULT '',
        gst_pct REAL DEFAULT 18.0,
        unit TEXT DEFAULT 'Pcs',
        image_path TEXT DEFAULT '',
        status TEXT DEFAULT 'In Stock',
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # Trigger to automatically update status when stock changes
    cursor.execute("""
    CREATE TRIGGER IF NOT EXISTS update_product_status_trigger
    AFTER UPDATE OF stock, min_stock ON products
    BEGIN
        UPDATE products
        SET status = CASE 
            WHEN NEW.stock <= 0 THEN 'Out of Stock'
            WHEN NEW.stock <= NEW.min_stock THEN 'Low Stock'
            ELSE 'In Stock'
        END
        WHERE id = NEW.id;
    END;
    """)

    # 4. Invoices Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS invoices (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        invoice_number TEXT UNIQUE NOT NULL,
        customer_id INTEGER NOT NULL,
        customer_name TEXT NOT NULL,
        invoice_date TEXT NOT NULL,
        due_date TEXT NOT NULL,
        subtotal REAL DEFAULT 0.0,
        discount_amount REAL DEFAULT 0.0,
        cgst_amount REAL DEFAULT 0.0,
        sgst_amount REAL DEFAULT 0.0,
        igst_amount REAL DEFAULT 0.0,
        grand_total REAL DEFAULT 0.0,
        payment_status TEXT DEFAULT 'Unpaid',
        payment_method TEXT DEFAULT 'Cash',
        terms TEXT DEFAULT '',
        notes TEXT DEFAULT '',
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (customer_id) REFERENCES customers (id) ON DELETE CASCADE
    );
    """)

    # 5. Invoice Items Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS invoice_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        invoice_id INTEGER NOT NULL,
        product_id INTEGER,
        product_name TEXT NOT NULL,
        hsn_code TEXT DEFAULT '',
        qty REAL DEFAULT 1.0,
        unit TEXT DEFAULT 'Pcs',
        price REAL DEFAULT 0.0,
        discount_pct REAL DEFAULT 0.0,
        gst_pct REAL DEFAULT 0.0,
        tax_amount REAL DEFAULT 0.0,
        total REAL DEFAULT 0.0,
        FOREIGN KEY (invoice_id) REFERENCES invoices (id) ON DELETE CASCADE,
        FOREIGN KEY (product_id) REFERENCES products (id) ON DELETE SET NULL
    );
    """)

    # 6. Expenses Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        expense_id TEXT UNIQUE NOT NULL,
        category TEXT NOT NULL,
        vendor_name TEXT DEFAULT '',
        amount REAL NOT NULL DEFAULT 0.0,
        expense_date TEXT NOT NULL,
        payment_mode TEXT DEFAULT 'Cash',
        receipt_path TEXT DEFAULT '',
        notes TEXT DEFAULT '',
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 7. Settings Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS settings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        key TEXT UNIQUE NOT NULL,
        value TEXT DEFAULT ''
    );
    """)

    # Default Settings
    default_settings = {
        'theme': 'White',
        'currency_symbol': '₹',
        'monthly_budget_limit': '50000',
        'terms_and_conditions': '1. Goods once sold will not be taken back.\n2. Interest @ 18% p.a. will be charged if payment is not made within due date.'
    }
    for key, val in default_settings.items():
        cursor.execute("INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)", (key, val))

    conn.commit()
    conn.close()

# --- COMPANY CRUD ---
def get_company():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM company WHERE id = 1")
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else {}

def update_company(data):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    UPDATE company SET
        name = ?, owner = ?, gst_number = ?, pan_number = ?, phone = ?,
        email = ?, website = ?, address = ?, state = ?, country = ?, pincode = ?,
        logo_path = ?, signature_path = ?, updated_at = CURRENT_TIMESTAMP
    WHERE id = 1
    """, (
        data.get('name', ''), data.get('owner', ''), data.get('gst_number', ''),
        data.get('pan_number', ''), data.get('phone', ''), data.get('email', ''),
        data.get('website', ''), data.get('address', ''), data.get('state', ''),
        data.get('country', 'India'), data.get('pincode', ''),
        data.get('logo_path', ''), data.get('signature_path', '')
    ))
    conn.commit()
    conn.close()

# --- CUSTOMERS CRUD ---
def get_all_customers():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT c.id, c.customer_id, c.name, c.phone, c.email, c.gst_number, c.address, c.state, c.country, c.pincode, c.notes,
               COALESCE((SELECT SUM(i.grand_total) 
                         FROM invoices i 
                         WHERE i.customer_id = c.id AND i.payment_status != 'Paid'), 0.0) AS outstanding_balance
        FROM customers c
        ORDER BY c.name ASC
    """)
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_customer_by_id(cid):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT c.id, c.customer_id, c.name, c.phone, c.email, c.gst_number, c.address, c.state, c.country, c.pincode, c.notes,
               COALESCE((SELECT SUM(i.grand_total) 
                         FROM invoices i 
                         WHERE i.customer_id = c.id AND i.payment_status != 'Paid'), 0.0) AS outstanding_balance
        FROM customers c
        WHERE c.id = ?
    """, (cid,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def add_customer(data):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO customers (customer_id, name, phone, email, gst_number, address, state, country, pincode, outstanding_balance, notes)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data['customer_id'], data['name'], data.get('phone', ''), data.get('email', ''),
        data.get('gst_number', ''), data.get('address', ''), data.get('state', ''),
        data.get('country', 'India'), data.get('pincode', ''), data.get('outstanding_balance', 0.0),
        data.get('notes', '')
    ))
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return new_id

def update_customer(cid, data):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    UPDATE customers SET
        name = ?, phone = ?, email = ?, gst_number = ?, address = ?,
        state = ?, country = ?, pincode = ?, outstanding_balance = ?, notes = ?
    WHERE id = ?
    """, (
        data['name'], data.get('phone', ''), data.get('email', ''), data.get('gst_number', ''),
        data.get('address', ''), data.get('state', ''), data.get('country', 'India'),
        data.get('pincode', ''), data.get('outstanding_balance', 0.0), data.get('notes', ''), cid
    ))
    conn.commit()
    conn.close()

def delete_customer(cid):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM customers WHERE id = ?", (cid,))
    conn.commit()
    conn.close()

def update_customer_balance(cid, amount_change):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE customers SET outstanding_balance = outstanding_balance + ? WHERE id = ?", (amount_change, cid))
    conn.commit()
    conn.close()

# --- PRODUCTS CRUD ---
def get_all_products():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM products ORDER BY name ASC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_product_by_id(pid):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM products WHERE id = ?", (pid,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def add_product(data):
    conn = get_connection()
    cursor = conn.cursor()
    stock = int(data.get('stock', 0))
    min_stock = int(data.get('min_stock', 5))
    status = "Out of Stock" if stock <= 0 else ("Low Stock" if stock <= min_stock else "In Stock")

    cursor.execute("""
    INSERT INTO products (product_id, name, category, description, price, cost_price, stock, min_stock, sku, barcode, hsn_code, gst_pct, unit, image_path, status)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data['product_id'], data['name'], data.get('category', 'General'), data.get('description', ''),
        data.get('price', 0.0), data.get('cost_price', 0.0), stock, min_stock,
        data.get('sku', ''), data.get('barcode', ''), data.get('hsn_code', ''),
        data.get('gst_pct', 18.0), data.get('unit', 'Pcs'), data.get('image_path', ''), status
    ))
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return new_id

def update_product(pid, data):
    conn = get_connection()
    cursor = conn.cursor()
    stock = int(data.get('stock', 0))
    min_stock = int(data.get('min_stock', 5))
    status = "Out of Stock" if stock <= 0 else ("Low Stock" if stock <= min_stock else "In Stock")

    cursor.execute("""
    UPDATE products SET
        name = ?, category = ?, description = ?, price = ?, cost_price = ?, stock = ?,
        min_stock = ?, sku = ?, barcode = ?, hsn_code = ?, gst_pct = ?, unit = ?,
        image_path = ?, status = ?
    WHERE id = ?
    """, (
        data['name'], data.get('category', 'General'), data.get('description', ''),
        data.get('price', 0.0), data.get('cost_price', 0.0), stock, min_stock,
        data.get('sku', ''), data.get('barcode', ''), data.get('hsn_code', ''),
        data.get('gst_pct', 18.0), data.get('unit', 'Pcs'), data.get('image_path', ''), status, pid
    ))
    conn.commit()
    conn.close()

def delete_product(pid):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM products WHERE id = ?", (pid,))
    conn.commit()
    conn.close()

def update_product_stock(pid, qty_change):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT stock, min_stock FROM products WHERE id = ?", (pid,))
    row = cursor.fetchone()
    if row:
        new_stock = max(0, row['stock'] + qty_change)
        min_stock = row['min_stock']
        status = "Out of Stock" if new_stock <= 0 else ("Low Stock" if new_stock <= min_stock else "In Stock")
        cursor.execute("UPDATE products SET stock = ?, status = ? WHERE id = ?", (new_stock, status, pid))
        conn.commit()
    conn.close()

# --- INVOICES CRUD ---
def generate_next_invoice_number():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT MAX(id) FROM invoices")
    row = cursor.fetchone()
    max_id = row[0] if (row and row[0] is not None) else 0
    conn.close()
    year_str = datetime.now().strftime("%y%m")
    return f"INV-{year_str}-{max_id + 1:04d}"

def get_all_invoices():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM invoices ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_invoice_by_id(inv_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM invoices WHERE id = ?", (inv_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        return None
    inv = dict(row)
    cursor.execute("SELECT * FROM invoice_items WHERE invoice_id = ?", (inv_id,))
    items = [dict(r) for r in cursor.fetchall()]
    inv['items'] = items
    conn.close()
    return inv

def add_invoice(inv_data, items_data):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO invoices (
        invoice_number, customer_id, customer_name, invoice_date, due_date,
        subtotal, discount_amount, cgst_amount, sgst_amount, igst_amount,
        grand_total, payment_status, payment_method, terms, notes
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        inv_data['invoice_number'], inv_data['customer_id'], inv_data['customer_name'],
        inv_data['invoice_date'], inv_data['due_date'], inv_data.get('subtotal', 0.0),
        inv_data.get('discount_amount', 0.0), inv_data.get('cgst_amount', 0.0),
        inv_data.get('sgst_amount', 0.0), inv_data.get('igst_amount', 0.0),
        inv_data.get('grand_total', 0.0), inv_data.get('payment_status', 'Unpaid'),
        inv_data.get('payment_method', 'Cash'), inv_data.get('terms', ''), inv_data.get('notes', '')
    ))
    inv_id = cursor.lastrowid

    for item in items_data:
        cursor.execute("""
        INSERT INTO invoice_items (
            invoice_id, product_id, product_name, hsn_code, qty, unit, price, discount_pct, gst_pct, tax_amount, total
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            inv_id, item.get('product_id'), item['product_name'], item.get('hsn_code', ''),
            item.get('qty', 1.0), item.get('unit', 'Pcs'), item.get('price', 0.0),
            item.get('discount_pct', 0.0), item.get('gst_pct', 0.0), item.get('tax_amount', 0.0),
            item.get('total', 0.0)
        ))
        # Reduce product stock
        if item.get('product_id'):
            cursor.execute("""
            UPDATE products SET stock = MAX(0, stock - ?) WHERE id = ?
            """, (item.get('qty', 1.0), item['product_id']))

    # Update customer outstanding balance if unpaid or partially paid
    if inv_data.get('payment_status') in ['Unpaid', 'Pending']:
        cursor.execute("UPDATE customers SET outstanding_balance = outstanding_balance + ? WHERE id = ?",
                       (inv_data.get('grand_total', 0.0), inv_data['customer_id']))

    conn.commit()
    conn.close()
    return inv_id

def update_invoice(inv_id, inv_data, items_data):
    conn = get_connection()
    cursor = conn.cursor()

    # Get old invoice details to revert stock and customer balance changes
    cursor.execute("SELECT * FROM invoices WHERE id = ?", (inv_id,))
    old_inv = cursor.fetchone()
    if old_inv:
        cursor.execute("SELECT * FROM invoice_items WHERE invoice_id = ?", (inv_id,))
        old_items = cursor.fetchall()

        # Restore product stock
        for oi in old_items:
            if oi['product_id']:
                cursor.execute("UPDATE products SET stock = stock + ? WHERE id = ?", (oi['qty'], oi['product_id']))

        # Revert old balance adjustment
        if old_inv['payment_status'] in ['Unpaid', 'Pending']:
            cursor.execute("UPDATE customers SET outstanding_balance = outstanding_balance - ? WHERE id = ?",
                           (old_inv['grand_total'], old_inv['customer_id']))

    # Update invoice details
    cursor.execute("""
    UPDATE invoices SET
        customer_id = ?, customer_name = ?, invoice_date = ?, due_date = ?,
        subtotal = ?, discount_amount = ?, cgst_amount = ?, sgst_amount = ?, igst_amount = ?,
        grand_total = ?, payment_status = ?, payment_method = ?, terms = ?, notes = ?
    WHERE id = ?
    """, (
        inv_data['customer_id'], inv_data['customer_name'], inv_data['invoice_date'],
        inv_data['due_date'], inv_data.get('subtotal', 0.0), inv_data.get('discount_amount', 0.0),
        inv_data.get('cgst_amount', 0.0), inv_data.get('sgst_amount', 0.0),
        inv_data.get('igst_amount', 0.0), inv_data.get('grand_total', 0.0),
        inv_data.get('payment_status', 'Unpaid'), inv_data.get('payment_method', 'Cash'),
        inv_data.get('terms', ''), inv_data.get('notes', ''), inv_id
    ))

    # Delete existing items and insert new ones
    cursor.execute("DELETE FROM invoice_items WHERE invoice_id = ?", (inv_id,))
    for item in items_data:
        cursor.execute("""
        INSERT INTO invoice_items (
            invoice_id, product_id, product_name, hsn_code, qty, unit, price, discount_pct, gst_pct, tax_amount, total
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            inv_id, item.get('product_id'), item['product_name'], item.get('hsn_code', ''),
            item.get('qty', 1.0), item.get('unit', 'Pcs'), item.get('price', 0.0),
            item.get('discount_pct', 0.0), item.get('gst_pct', 0.0), item.get('tax_amount', 0.0),
            item.get('total', 0.0)
        ))
        if item.get('product_id'):
            cursor.execute("UPDATE products SET stock = MAX(0, stock - ?) WHERE id = ?", (item.get('qty', 1.0), item['product_id']))

    # Apply new balance adjustment
    if inv_data.get('payment_status') in ['Unpaid', 'Pending']:
        cursor.execute("UPDATE customers SET outstanding_balance = outstanding_balance + ? WHERE id = ?",
                       (inv_data.get('grand_total', 0.0), inv_data['customer_id']))

    conn.commit()
    conn.close()

def delete_invoice(inv_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM invoices WHERE id = ?", (inv_id,))
    old_inv = cursor.fetchone()
    if old_inv:
        cursor.execute("SELECT * FROM invoice_items WHERE invoice_id = ?", (inv_id,))
        old_items = cursor.fetchall()
        for oi in old_items:
            if oi['product_id']:
                cursor.execute("UPDATE products SET stock = stock + ? WHERE id = ?", (oi['qty'], oi['product_id']))

        if old_inv['payment_status'] in ['Unpaid', 'Pending']:
            cursor.execute("UPDATE customers SET outstanding_balance = MAX(0, outstanding_balance - ?) WHERE id = ?",
                           (old_inv['grand_total'], old_inv['customer_id']))

    cursor.execute("DELETE FROM invoice_items WHERE invoice_id = ?", (inv_id,))
    cursor.execute("DELETE FROM invoices WHERE id = ?", (inv_id,))
    conn.commit()
    conn.close()

# --- EXPENSES CRUD ---
def generate_next_expense_id():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM expenses")
    count = cursor.fetchone()[0]
    conn.close()
    return f"EXP-{count + 1:04d}"

def get_all_expenses():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM expenses ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def add_expense(data):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO expenses (expense_id, category, vendor_name, amount, expense_date, payment_mode, receipt_path, notes)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data['expense_id'], data['category'], data.get('vendor_name', ''),
        data.get('amount', 0.0), data['expense_date'], data.get('payment_mode', 'Cash'),
        data.get('receipt_path', ''), data.get('notes', '')
    ))
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return new_id

def update_expense(exp_id, data):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    UPDATE expenses SET
        category = ?, vendor_name = ?, amount = ?, expense_date = ?,
        payment_mode = ?, receipt_path = ?, notes = ?
    WHERE id = ?
    """, (
        data['category'], data.get('vendor_name', ''), data.get('amount', 0.0),
        data['expense_date'], data.get('payment_mode', 'Cash'),
        data.get('receipt_path', ''), data.get('notes', ''), exp_id
    ))
    conn.commit()
    conn.close()

def delete_expense(exp_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM expenses WHERE id = ?", (exp_id,))
    conn.commit()
    conn.close()

# --- SETTINGS CRUD ---
def get_setting(key, default=''):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT value FROM settings WHERE key = ?", (key,))
    row = cursor.fetchone()
    conn.close()
    return row['value'] if row else default

def set_setting(key, value):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, str(value)))
    conn.commit()
    conn.close()

def get_all_settings():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM settings")
    rows = cursor.fetchall()
    conn.close()
    return {row['key']: row['value'] for row in rows}

# Initialize DB automatically upon import
init_db()
