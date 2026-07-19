import sys
import os

# Add local directory to path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(BASE_DIR)

import database as db

def seed():
    print("Initializing database schema...")
    db.init_db()

    # 1. Seed Company Profile
    print("Seeding Company Profile...")
    company_data = {
        'name': 'Gigglade Tech Solutions Pvt Ltd',
        'owner': 'Rajesh Kumar',
        'gst_number': '29ABCDE1234F1Z5',
        'pan_number': 'ABCDE1234F',
        'phone': '+91 9876543210',
        'email': 'contact@gigglade.in',
        'website': 'https://gigglade.in',
        'address': '102 MG Road, Indiranagar',
        'state': 'Karnataka',
        'country': 'India',
        'pincode': '560038',
        'logo_path': '',
        'signature_path': ''
    }
    db.update_company(company_data)

    # 2. Seed Customers
    print("Seeding Indian Customers...")
    existing_custs = db.get_all_customers()
    if len(existing_custs) < 4:
        customers = [
            {
                'customer_id': 'CUST-0001',
                'name': 'Ananya Sharma',
                'phone': '+91 9845012345',
                'email': 'ananya@sharmatech.com',
                'gst_number': '29AAAAA0000A1Z5',
                'address': '12 Brigade Road, Ashok Nagar',
                'state': 'Karnataka',
                'country': 'India',
                'pincode': '560025',
                'outstanding_balance': 15500.0,
                'notes': 'Key enterprise software client'
            },
            {
                'customer_id': 'CUST-0002',
                'name': 'Vikram Malhotra',
                'phone': '+91 9820098765',
                'email': 'vikram@malhotraent.in',
                'gst_number': '27BBBBB1111B1Z3',
                'address': '45 Link Road, Andheri West',
                'state': 'Maharashtra',
                'country': 'India',
                'pincode': '400053',
                'outstanding_balance': 42000.0,
                'notes': 'Bulk hardware purchaser'
            },
            {
                'customer_id': 'CUST-0003',
                'name': 'Priya Patel',
                'phone': '+91 9712345678',
                'email': 'priya@pateltraders.com',
                'gst_number': '24CCCCC2222C1Z1',
                'address': '88 SG Highway, Bodakdev',
                'state': 'Gujarat',
                'country': 'India',
                'pincode': '380054',
                'outstanding_balance': 0.0,
                'notes': 'Prompt payment history'
            },
            {
                'customer_id': 'CUST-0004',
                'name': 'Rohan Gupta',
                'phone': '+91 9811122233',
                'email': 'rohan@guptaretail.in',
                'gst_number': '07DDDDD3333D1Z9',
                'address': '15 Inner Circle, Connaught Place',
                'state': 'Delhi',
                'country': 'India',
                'pincode': '110001',
                'outstanding_balance': 8250.0,
                'notes': 'Retail partner'
            }
        ]
        for c in customers:
            try:
                db.add_customer(c)
            except Exception as e:
                print(f"Customer add skipped: {e}")

    # 3. Seed Products
    print("Seeding Products...")
    existing_prods = db.get_all_products()
    if len(existing_prods) < 4:
        products = [
            {
                'product_id': 'PROD-0001',
                'name': 'Gigglade ERP Cloud Subscription (1 Year)',
                'category': 'Software',
                'description': 'Annual multi-user cloud ERP software subscription',
                'price': 25000.0,
                'cost_price': 10000.0,
                'stock': 45,
                'min_stock': 5,
                'sku': 'SW-ERP-ANNUAL',
                'barcode': '8901234567890',
                'hsn_code': '998313',
                'gst_pct': 18.0,
                'unit': 'Pack',
                'image_path': ''
            },
            {
                'product_id': 'PROD-0002',
                'name': 'Thermal Receipt Printer 80mm USB+LAN',
                'category': 'Hardware',
                'description': 'High speed thermal POS bill printer with cutter',
                'price': 4500.0,
                'cost_price': 2800.0,
                'stock': 12,
                'min_stock': 3,
                'sku': 'HW-POS-80MM',
                'barcode': '8901234567891',
                'hsn_code': '844332',
                'gst_pct': 18.0,
                'unit': 'Pcs',
                'image_path': ''
            },
            {
                'product_id': 'PROD-0003',
                'name': 'Wireless 2D Barcode Scanner',
                'category': 'Hardware',
                'description': 'Bluetooth 2.4G handheld scanner for QR and barcodes',
                'price': 2200.0,
                'cost_price': 1200.0,
                'stock': 8,
                'min_stock': 4,
                'sku': 'HW-SCAN-2D',
                'barcode': '8901234567892',
                'hsn_code': '847160',
                'gst_pct': 18.0,
                'unit': 'Pcs',
                'image_path': ''
            },
            {
                'product_id': 'PROD-0004',
                'name': 'Premium Thermal Paper Rolls (Pack of 10)',
                'category': 'Supplies',
                'description': 'High brightness BPA-free thermal paper rolls 80mmx50mm',
                'price': 450.0,
                'cost_price': 220.0,
                'stock': 2,
                'min_stock': 10,
                'sku': 'SUP-ROLL-10PK',
                'barcode': '8901234567893',
                'hsn_code': '481190',
                'gst_pct': 12.0,
                'unit': 'Box',
                'image_path': ''
            }
        ]
        for p in products:
            try:
                db.add_product(p)
            except Exception as e:
                print(f"Product add skipped: {e}")

    # 4. Seed Expenses
    print("Seeding Operational Expenses...")
    existing_exps = db.get_all_expenses()
    if len(existing_exps) < 4:
        expenses = [
            {
                'expense_id': 'EXP-0001',
                'category': 'Office Rent',
                'vendor_name': 'Prestige Tech Park Developers',
                'amount': 35000.0,
                'expense_date': '2026-06-01',
                'payment_mode': 'Bank Transfer',
                'receipt_path': '',
                'notes': 'Monthly office space rent for June 2026'
            },
            {
                'expense_id': 'EXP-0002',
                'category': 'Software & Subscriptions',
                'vendor_name': 'AWS Cloud Services India',
                'amount': 12450.0,
                'expense_date': '2026-06-10',
                'payment_mode': 'Credit Card',
                'receipt_path': '',
                'notes': 'Production server hosting and cloud storage'
            },
            {
                'expense_id': 'EXP-0003',
                'category': 'Electricity & Utilities',
                'vendor_name': 'BESCOM Bengaluru',
                'amount': 4800.0,
                'expense_date': '2026-06-15',
                'payment_mode': 'UPI',
                'receipt_path': '',
                'notes': 'Office electricity bill payment'
            },
            {
                'expense_id': 'EXP-0004',
                'category': 'Office Supplies',
                'vendor_name': 'Reliance Digital Retail',
                'amount': 2100.0,
                'expense_date': '2026-06-20',
                'payment_mode': 'Cash',
                'receipt_path': '',
                'notes': 'Pantry and stationery supplies'
            }
        ]
        for e in expenses:
            try:
                db.add_expense(e)
            except Exception as ex:
                print(f"Expense add skipped: {ex}")

    print("Data seeding completed successfully!")

if __name__ == "__main__":
    seed()
