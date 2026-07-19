import sys
import os
import random
from datetime import datetime, timedelta

# Add local directory to path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(BASE_DIR)

import database as db

def seed_gujarat_data():
    print("Initializing Database...")
    db.init_db()
    
    conn = db.get_connection()
    cursor = conn.cursor()
    
    # 1. Clear Existing Tables
    print("Clearing tables...")
    cursor.execute("DELETE FROM invoice_items")
    cursor.execute("DELETE FROM invoices")
    cursor.execute("DELETE FROM expenses")
    cursor.execute("DELETE FROM products")
    cursor.execute("DELETE FROM customers")
    cursor.execute("DELETE FROM company")
    cursor.execute("DELETE FROM settings")
    conn.commit()
    
    # Re-insert company (located in Gujarat for intra-state GST match)
    cursor.execute("""
        INSERT OR REPLACE INTO company (id, name, owner, gst_number, pan_number, phone, email, website, address, state, country, pincode) 
        VALUES (1, 'Gigglade Gujarat Tech Solutions', 'Jayesh Patel', '24ABCDE1234F1Z5', 'ABCDE1234F', '+91 9712345678', 'contact@gigglade.in', 'www.gigglade.in', '401 Shapath V, SG Highway', 'Gujarat', 'India', '380054')
    """)
    
    # Default Settings
    default_settings = {
        'theme': 'White',
        'currency_symbol': '₹',
        'monthly_budget_limit': '80000',
        'terms_and_conditions': '1. Goods once sold will not be taken back.\n2. Interest @ 18% p.a. will be charged if payment is not made within due date.'
    }
    for key, val in default_settings.items():
        cursor.execute("INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)", (key, val))
    conn.commit()

    # 2. Insert 20 Customers (All from Gujarat!)
    print("Inserting 20 Gujarat Customers...")
    gujarat_cities = [
        "Ahmedabad", "Surat", "Vadodara", "Rajkot", "Gandhinagar", 
        "Bhavnagar", "Jamnagar", "Junagadh", "Anand", "Navsari", 
        "Morbi", "Nadiad", "Mehsana", "Bhuj", "Porbandar", 
        "Valsad", "Vapi", "Bharuch", "Godhra", "Patan"
    ]
    
    gujarat_names = [
        "Aarav Patel", "Dhruv Shah", "Mansi Mehta", "Rohan Trivedi", "Pooja Gada",
        "Vikram Vora", "Hiren Joshi", "Kinjal Vyas", "Nilesh Choksi", "Shweta Sanghavi",
        "Rajesh Parmar", "Deepa Solanki", "Jayesh Jani", "Hetal Panchal", "Bhavesh Bhatt",
        "Nirav Gandhi", "Alpa Raval", "Hardik Acharya", "Pratik Dave", "Megha Sheth"
    ]
    
    seeded_customers = []
    for idx, name in enumerate(gujarat_names):
        c_id = f"CUST-{idx+1:04d}"
        city = gujarat_cities[idx % len(gujarat_cities)]
        gst = f"24{chr(65 + (idx % 26))}{chr(66 + (idx % 26))}AAA{random.randint(1000, 9999)}{chr(65 + (idx % 26))}1Z{idx % 10}"
        balance = float(random.choice([0, 4500, 15000, 28000, 0, 8500]))
        
        cursor.execute("""
            INSERT INTO customers (customer_id, name, phone, email, gst_number, address, state, country, pincode, outstanding_balance, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            c_id, name, f"+91 9712{random.randint(10000, 99999)}",
            f"{name.lower().replace(' ', '')}@gmail.com", gst,
            f"{random.randint(11, 405)}, Business Hub, near Circle, {city}", "Gujarat", "India",
            str(random.randint(380001, 396445)), balance, f"Premium client based in {city}, Gujarat"
        ))
        cust_id = cursor.lastrowid
        seeded_customers.append({
            'id': cust_id,
            'customer_id': c_id,
            'name': name,
            'state': "Gujarat",
            'gst_number': gst
        })
    conn.commit()

    # 3. Insert 12 Products
    print("Inserting 12 Products...")
    product_templates = [
        ("Gigglade ERP Enterprise License (Annual)", "Software", 45000.0, 15000.0, 30, 5, "SW-ERP-ENT", "998313", 18.0, "Pack"),
        ("Gigglade CRM Cloud Portal (1 Year)", "Software", 18000.0, 6000.0, 50, 5, "SW-CRM-CLOUD", "998313", 18.0, "Pack"),
        ("Premium POS Thermal Receipt Printer 80mm", "Hardware", 4800.0, 2600.0, 20, 3, "HW-POS-80", "844332", 18.0, "Pcs"),
        ("Omnidirectional 2D Barcode Scanner", "Hardware", 3500.0, 1800.0, 25, 4, "HW-SCAN-2D", "847160", 18.0, "Pcs"),
        ("Thermal Paper Billing Rolls (Pack of 50)", "Supplies", 1200.0, 550.0, 45, 10, "SUP-THERM-50", "481190", 12.0, "Box"),
        ("Gigglade POS Android Billing Terminal", "Hardware", 12500.0, 7200.0, 12, 2, "HW-POS-AND", "847130", 18.0, "Pcs"),
        ("Wireless Desktop Keyboard & Mouse Combo", "Hardware", 1800.0, 950.0, 35, 5, "HW-KEY-COM", "847160", 18.0, "Pcs"),
        ("Laser Barcode Label Printer USB+Bluetooth", "Hardware", 9500.0, 5200.0, 10, 2, "HW-LBL-PRN", "844332", 18.0, "Pcs"),
        ("Billing & Cash Drawer heavy duty metal", "Hardware", 3800.0, 1900.0, 15, 3, "HW-CASH-DRW", "830300", 18.0, "Pcs"),
        ("A4 Photocopy Paper 75GSM (Box of 5 Reams)", "Supplies", 1150.0, 620.0, 40, 8, "SUP-A4-BOX", "480256", 12.0, "Box"),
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

    # 4. Insert 20 Expenses
    print("Inserting 20 Expenses...")
    expense_categories = [
        ("Office Rent", "GIDC Spaces Gujarat", 38000.0, "Bank Transfer"),
        ("Software & Subscriptions", "AWS Cloud Services", 14500.0, "Credit Card"),
        ("Electricity & Utilities", "UGVCL Gujarat", 4500.0, "UPI"),
        ("Electricity & Utilities", "GTPL Hathway", 1800.0, "UPI"),
        ("Office Supplies", "D-Mart Ahmedabad", 2600.0, "Cash"),
        ("Salaries & Wages", "Employee Salaries Batch", 95000.0, "Bank Transfer"),
        ("Marketing & Ads", "Meta Ads India", 15000.0, "Credit Card"),
        ("Travel & Conveyance", "Local Travels", 3200.0, "UPI")
    ]
    
    for i in range(20):
        category, vendor, base_amt, mode = random.choice(expense_categories)
        amount = round(base_amt * random.uniform(0.9, 1.1), 2)
        days_ago = random.randint(3, 110)
        exp_date = (datetime.now() - timedelta(days=days_ago)).strftime('%Y-%m-%d')
        
        cursor.execute("""
            INSERT INTO expenses (expense_id, category, vendor_name, amount, expense_date, payment_mode, receipt_path, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            f"EXP-{i+1:04d}", category, vendor, amount, exp_date, mode, "",
            f"Operational expenses for {category}."
        ))
    conn.commit()

    # 5. Insert 25 Sales Invoices
    print("Inserting 25 Invoices...")
    invoice_dates = []
    for i in range(25):
        days_ago = random.randint(3, 100)
        invoice_dates.append(datetime.now() - timedelta(days=days_ago))
    invoice_dates.sort()
    
    for idx, inv_date in enumerate(invoice_dates):
        cust = random.choice(seeded_customers)
        inv_no = f"INV-260{idx+1:02d}"
        
        items_count = random.randint(1, 3)
        inv_products = random.sample(seeded_products, items_count)
        
        subtotal = 0.0
        total_discount = 0.0
        total_cgst = 0.0
        total_sgst = 0.0
        total_igst = 0.0
        
        invoice_items_rows = []
        
        # Since both Company and Customers are in Gujarat, this is all Intra-state GST (CGST + SGST)!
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
            
            total_cgst += tax_amt / 2.0
            total_sgst += tax_amt / 2.0
                
            line_total = taxable_val + tax_amt
            
            invoice_items_rows.append((
                p['id'], p['name'], p['hsn_code'], qty, p['unit'], price, disc_pct, gst_pct, tax_amt, line_total
            ))
            
        grand_total = subtotal - total_discount + total_cgst + total_sgst
        status = random.choice(["Paid", "Unpaid", "Pending"])
        method = random.choice(["UPI", "Bank Transfer", "Cash"])
        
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
            grand_total, status, method, "1. Subject to Gujarat jurisdiction.", "Thank you!"
        ))
        inv_db_id = cursor.lastrowid
        
        for item in invoice_items_rows:
            cursor.execute("""
                INSERT INTO invoice_items (
                    invoice_id, product_id, product_name, hsn_code, qty, unit, price, discount_pct, gst_pct, tax_amount, total
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (inv_db_id, item[0], item[1], item[2], item[3], item[4], item[5], item[6], item[7], item[8], item[9]))
            
    conn.commit()
    conn.close()
    print("Gujarat database seeding completed successfully!")

if __name__ == "__main__":
    seed_gujarat_data()
