import sys
import os
import random
from datetime import datetime, timedelta

# Add local directory to path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(BASE_DIR)

import database as db

def seed_rich_data():
    print("Initializing/Rebuilding Database...")
    db.init_db()
    
    conn = db.get_connection()
    cursor = conn.cursor()
    
    # 1. Clear Existing Tables
    print("Clearing existing tables for a fresh rich seed...")
    cursor.execute("DELETE FROM invoice_items")
    cursor.execute("DELETE FROM invoices")
    cursor.execute("DELETE FROM expenses")
    cursor.execute("DELETE FROM products")
    cursor.execute("DELETE FROM customers")
    cursor.execute("DELETE FROM company")
    cursor.execute("DELETE FROM settings")
    conn.commit()
    
    # Re-insert default company
    cursor.execute("INSERT OR REPLACE INTO company (id, name, owner, gst_number, pan_number, phone, email, website, address, state, country, pincode) VALUES (1, 'Gigglade Tech Solutions Pvt Ltd', 'Rajesh Kumar', '29ABCDE1234F1Z5', 'ABCDE1234F', '+91 9876543210', 'info@gigglade.in', 'www.gigglade.in', '102 MG Road, Indiranagar', 'Karnataka', 'India', '560038')")
    
    # Default Settings
    default_settings = {
        'theme': 'White',
        'currency_symbol': '₹',
        'monthly_budget_limit': '75000',
        'terms_and_conditions': '1. Goods once sold will not be taken back.\n2. Interest @ 18% p.a. will be charged if payment is not made within due date.'
    }
    for key, val in default_settings.items():
        cursor.execute("INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)", (key, val))
    conn.commit()

    # 2. Insert ~12 Indian Customers
    print("Inserting 12 Indian Customers...")
    indian_states = ["Karnataka", "Maharashtra", "Gujarat", "Delhi", "Tamil Nadu", "Telangana", "Uttar Pradesh", "West Bengal"]
    customer_names = [
        ("Ananya Sharma", "29AAAAA1111A1Z1", "Karnataka", "Bengaluru"),
        ("Vikram Malhotra", "27BBBBB2222B1Z2", "Maharashtra", "Mumbai"),
        ("Priya Patel", "24CCCCC3333C1Z3", "Gujarat", "Ahmedabad"),
        ("Rohan Gupta", "07DDDDD4444D1Z4", "Delhi", "New Delhi"),
        ("Karthik Srinivasan", "33EEEEE5555E1Z5", "Tamil Nadu", "Chennai"),
        ("Sneha Reddy", "36FFFFF6666F1Z6", "Telangana", "Hyderabad"),
        ("Abhishek Mishra", "09GGGGG7777G1Z7", "Uttar Pradesh", "Noida"),
        ("Amit Banerjee", "19HHHHH8888H1Z8", "West Bengal", "Kolkata"),
        ("Pooja Nair", "32IIIII9999I1Z9", "Kerala", "Kochi"),
        ("Sandeep Dhillon", "03JJJJJ0000J1Z0", "Punjab", "Amritsar"),
        ("Neha Saxena", "09KKKKK1111K1Z1", "Uttar Pradesh", "Lucknow"),
        ("Rahul Verma", "27LLLLL2222L1Z2", "Maharashtra", "Pune")
    ]
    
    seeded_customers = []
    for idx, (name, gst, state, city) in enumerate(customer_names):
        c_id = f"CUST-{idx+1:04d}"
        balance = float(random.choice([0, 5000, 12500, 32000, 45000, 0, 7500]))
        cursor.execute("""
            INSERT INTO customers (customer_id, name, phone, email, gst_number, address, state, country, pincode, outstanding_balance, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            c_id, name, f"+91 {random.randint(9000000000, 9999999999)}",
            f"{name.lower().replace(' ', '')}@gmail.com", gst,
            f"{random.randint(10, 250)}, Park Street, {city}", state, "India",
            str(random.randint(110001, 700001)), balance, f"Premium business client from {state}"
        ))
        cust_id = cursor.lastrowid
        seeded_customers.append({
            'id': cust_id,
            'customer_id': c_id,
            'name': name,
            'state': state,
            'gst_number': gst
        })
    conn.commit()

    # 3. Insert ~12 Products
    print("Inserting 12 Products...")
    product_templates = [
        ("Gigglade ERP Enterprise License (Annual)", "Software", 45000.0, 15000.0, 25, 5, "SW-ERP-ENT", "998313", 18.0, "Pack"),
        ("Gigglade CRM Cloud Portal (1 Year)", "Software", 18000.0, 6000.0, 40, 5, "SW-CRM-CLOUD", "998313", 18.0, "Pack"),
        ("Premium POS Thermal Receipt Printer 80mm", "Hardware", 4800.0, 2600.0, 15, 3, "HW-POS-80", "844332", 18.0, "Pcs"),
        ("Omnidirectional 2D Barcode Scanner", "Hardware", 3500.0, 1800.0, 18, 4, "HW-SCAN-2D", "847160", 18.0, "Pcs"),
        ("Thermal Paper Billing Rolls (Pack of 50)", "Supplies", 1200.0, 550.0, 30, 10, "SUP-THERM-50", "481190", 12.0, "Box"),
        ("Gigglade POS Android Billing Terminal", "Hardware", 12500.0, 7200.0, 8, 2, "HW-POS-AND", "847130", 18.0, "Pcs"),
        ("Wireless Desktop Keyboard & Mouse Combo", "Hardware", 1800.0, 950.0, 22, 5, "HW-KEY-COM", "847160", 18.0, "Pcs"),
        ("Laser Barcode Label Printer USB+Bluetooth", "Hardware", 9500.0, 5200.0, 6, 2, "HW-LBL-PRN", "844332", 18.0, "Pcs"),
        ("Billing & Cash Drawer heavy duty metal", "Hardware", 3800.0, 1900.0, 12, 3, "HW-CASH-DRW", "830300", 18.0, "Pcs"),
        ("A4 Photocopy Paper 75GSM (Box of 5 Reams)", "Supplies", 1150.0, 620.0, 25, 8, "SUP-A4-BOX", "480256", 12.0, "Box"),
        ("Custom Business Card Designing & Printing", "Services", 850.0, 300.0, 100, 0, "SRV-CARD-PRN", "998912", 18.0, "Pack"),
        ("Technical ERP Setup & Consulting Hour", "Services", 2500.0, 800.0, 200, 0, "SRV-CONSULT", "998311", 18.0, "Hour")
    ]
    
    seeded_products = []
    for idx, (name, cat, price, cost, stock, min_st, sku, hsn, gst, unit) in enumerate(product_templates):
        p_id = f"PROD-{idx+1:04d}"
        cursor.execute("""
            INSERT INTO products (product_id, name, category, description, price, cost_price, stock, min_stock, sku, barcode, hsn_code, gst_pct, unit, image_path, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            p_id, name, cat, f"Premium {name} for retail and enterprises.", price, cost, stock, min_st,
            sku, f"890123456{idx:04d}", hsn, gst, unit, "", "In Stock" if stock > min_st else "Low Stock"
        ))
        prod_id = cursor.lastrowid
        seeded_products.append({
            'id': prod_id,
            'name': name,
            'price': price,
            'hsn_code': hsn,
            'gst_pct': gst,
            'unit': unit
        })
    conn.commit()

    # 4. Insert ~20 Operational Expenses (spread across dates)
    print("Inserting 20 Operational Expenses...")
    expense_categories = [
        ("Office Rent", "Prestige Tech Spaces", 45000.0, "Bank Transfer"),
        ("Software & Subscriptions", "Amazon Web Services India", 18450.0, "Credit Card"),
        ("Electricity & Utilities", "BESCOM Bengaluru", 5400.0, "UPI"),
        ("Electricity & Utilities", "ACT Fiber Cables", 2400.0, "UPI"),
        ("Office Supplies", "Reliance Retail Ltd", 3800.0, "Cash"),
        ("Salaries & Wages", "Salary Transfer Batch", 120000.0, "Bank Transfer"),
        ("Marketing & Ads", "Google Ads India", 25000.0, "Credit Card"),
        ("Travel & Conveyance", "Ola/Uber Cabs Pvt Ltd", 4120.0, "UPI"),
        ("Miscellaneous", "Chai Point Corporate", 1850.0, "Cash"),
        ("Miscellaneous", "Vista Print Services", 3200.0, "Credit Card")
    ]
    
    for i in range(20):
        category, vendor, base_amt, mode = random.choice(expense_categories)
        # Randomize amount by +/- 15%
        amount = round(base_amt * random.uniform(0.85, 1.15), 2)
        # Dates in last 4 months
        days_ago = random.randint(5, 120)
        exp_date = (datetime.now() - timedelta(days=days_ago)).strftime('%Y-%m-%d')
        
        cursor.execute("""
            INSERT INTO expenses (expense_id, category, vendor_name, amount, expense_date, payment_mode, receipt_path, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            f"EXP-{i+1:04d}", category, vendor, amount, exp_date, mode, "",
            f"Business related {category} cost logged for operations."
        ))
    conn.commit()

    # 5. Insert ~25 Sales Invoices with Multiple Items
    print("Inserting 25 Sales Invoices...")
    invoice_dates = []
    for i in range(25):
        days_ago = random.randint(3, 110)
        invoice_dates.append(datetime.now() - timedelta(days=days_ago))
    invoice_dates.sort() # Sort chronologically
    
    for idx, inv_date in enumerate(invoice_dates):
        cust = random.choice(seeded_customers)
        inv_no = f"INV-260{idx+1:02d}"
        
        # Select 1 to 3 random products for the invoice
        items_count = random.randint(1, 3)
        inv_products = random.sample(seeded_products, items_count)
        
        subtotal = 0.0
        total_discount = 0.0
        total_cgst = 0.0
        total_sgst = 0.0
        total_igst = 0.0
        
        invoice_items_rows = []
        
        # Check Inter-state vs Intra-state (Company state is Karnataka)
        is_interstate = cust['state'].strip().lower() != "karnataka"
        
        for p in inv_products:
            qty = float(random.choice([1, 2, 5]))
            price = p['price']
            disc_pct = float(random.choice([0, 5, 10]))
            line_subtotal = price * qty
            disc_amt = line_subtotal * (disc_pct / 100.0)
            taxable_val = line_subtotal - disc_amt
            
            gst_pct = p['gst_pct']
            tax_amt = taxable_val * (gst_pct / 100.0)
            
            subtotal += line_subtotal
            total_discount += disc_amt
            
            if is_interstate:
                total_igst += tax_amt
            else:
                total_cgst += tax_amt / 2.0
                total_sgst += tax_amt / 2.0
                
            line_total = taxable_val + tax_amt
            
            invoice_items_rows.append((
                p['id'], p['name'], p['hsn_code'], qty, p['unit'], price, disc_pct, gst_pct, tax_amt, line_total
            ))
            
        grand_total = subtotal - total_discount + total_cgst + total_sgst + total_igst
        status = random.choice(["Paid", "Unpaid", "Pending"])
        method = random.choice(["UPI", "Bank Transfer", "Cash", "Cheque"])
        
        # Insert invoice
        cursor.execute("""
            INSERT INTO invoices (
                invoice_number, customer_id, customer_name, invoice_date, due_date,
                subtotal, discount_amount, cgst_amount, sgst_amount, igst_amount,
                grand_total, payment_status, payment_method, terms, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            inv_no, cust['id'], cust['name'], inv_date.strftime('%Y-%m-%d'),
            (inv_date + timedelta(days=15)).strftime('%Y-%m-%d'),
            subtotal, total_discount, total_cgst, total_sgst, total_igst,
            grand_total, status, method, "1. Paid amount is non-refundable.", "Thank you for shopping!"
        ))
        inv_db_id = cursor.lastrowid
        
        # Insert invoice items
        for item in invoice_items_rows:
            cursor.execute("""
                INSERT INTO invoice_items (
                    invoice_id, product_id, product_name, hsn_code, qty, unit, price, discount_pct, gst_pct, tax_amount, total
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (inv_db_id, item[0], item[1], item[2], item[3], item[4], item[5], item[6], item[7], item[8], item[9]))
            
    conn.commit()
    conn.close()
    print("Database Rich Seeding Completed successfully!")

if __name__ == "__main__":
    seed_rich_data()
