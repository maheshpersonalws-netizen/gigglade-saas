import os
import qrcode
from fpdf import FPDF
import database as db

class InvoicePDF(FPDF):
    def __init__(self, company_data):
        super().__init__(orientation='P', unit='mm', format='A4')
        self.company = company_data
        self.set_auto_page_break(auto=True, margin=15)

    def header(self):
        # Top Header Banner
        self.set_font('Helvetica', 'B', 16)
        self.set_text_color(5, 150, 105) # Green accent
        
        logo_path = self.company.get('logo_path', '')
        if logo_path and os.path.exists(logo_path):
            try:
                self.image(logo_path, x=10, y=10, w=30)
                self.set_x(45)
            except Exception:
                pass
        
        self.cell(0, 8, self.company.get('name', 'Gigglade Enterprises'), ln=1)
        self.set_font('Helvetica', '', 9)
        self.set_text_color(100, 116, 139)
        
        addr = f"{self.company.get('address', '')}, {self.company.get('state', '')} - {self.company.get('pincode', '')}"
        contact = f"Phone: {self.company.get('phone', 'N/A')} | Email: {self.company.get('email', 'N/A')}"
        gst_str = f"GSTIN: {self.company.get('gst_number', 'N/A')} | PAN: {self.company.get('pan_number', 'N/A')}"
        
        if logo_path and os.path.exists(logo_path):
            self.set_x(45)
        self.cell(0, 4, addr, ln=1)
        if logo_path and os.path.exists(logo_path):
            self.set_x(45)
        self.cell(0, 4, contact, ln=1)
        if logo_path and os.path.exists(logo_path):
            self.set_x(45)
        self.cell(0, 4, gst_str, ln=1)
        
        self.ln(5)
        self.set_draw_color(226, 232, 240)
        self.set_line_width(0.5)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font('Helvetica', 'I', 8)
        self.set_text_color(148, 163, 184)
        self.cell(0, 10, 'Thank you for your business! | Generated via Gigglade Business Suite v2.0', align='C')

def generate_invoice_pdf(invoice_id):
    inv = db.get_invoice_by_id(invoice_id)
    if not inv:
        raise ValueError(f"Invoice ID {invoice_id} not found.")
        
    company = db.get_company()
    customer = db.get_customer_by_id(inv['customer_id'])
    
    pdf = InvoicePDF(company)
    pdf.add_page()
    
    # Title & Metadata Section
    pdf.set_font('Helvetica', 'B', 14)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(100, 7, "TAX INVOICE", ln=0)
    pdf.set_font('Helvetica', 'B', 10)
    pdf.cell(90, 7, f"Invoice #: {inv['invoice_number']}", ln=1, align='R')
    
    pdf.set_font('Helvetica', '', 9)
    pdf.set_text_color(71, 85, 105)
    pdf.cell(100, 5, f"Date: {inv['invoice_date']}", ln=0)
    pdf.cell(90, 5, f"Due Date: {inv['due_date']}", ln=1, align='R')
    pdf.cell(100, 5, f"Payment Method: {inv.get('payment_method','Cash')}", ln=0)
    pdf.cell(90, 5, f"Status: {inv.get('payment_status','Unpaid')}", ln=1, align='R')
    pdf.ln(4)
    
    # Bill To Box
    pdf.set_fill_color(248, 250, 252)
    pdf.rect(10, pdf.get_y(), 190, 25, style='F')
    pdf.set_xy(12, pdf.get_y() + 2)
    pdf.set_font('Helvetica', 'B', 9)
    pdf.set_text_color(30, 41, 59)
    pdf.cell(0, 4, "BILLED TO:", ln=1)
    
    pdf.set_font('Helvetica', 'B', 10)
    pdf.set_x(12)
    pdf.cell(0, 5, inv['customer_name'], ln=1)
    
    pdf.set_font('Helvetica', '', 9)
    pdf.set_text_color(71, 85, 105)
    if customer:
        pdf.set_x(12)
        pdf.cell(0, 4, f"Address: {customer.get('address','N/A')}, {customer.get('state','')}", ln=1)
        pdf.set_x(12)
        pdf.cell(0, 4, f"GSTIN: {customer.get('gst_number','N/A')} | Phone: {customer.get('phone','N/A')}", ln=1)
    else:
        pdf.set_x(12)
        pdf.cell(0, 4, "Customer Details N/A", ln=1)
        
    pdf.ln(8)
    
    # Table Header
    pdf.set_fill_color(5, 150, 105) # Accent Green
    pdf.set_text_color(255, 255, 255)
    pdf.set_font('Helvetica', 'B', 9)
    
    col_w = [10, 65, 20, 15, 25, 20, 35] # Total 190mm
    headers = ["#", "Item Description", "HSN", "Qty", "Price (INR)", "GST%", "Total (INR)"]
    
    for w, h in zip(col_w, headers):
        pdf.cell(w, 7, h, border=0, fill=True, align='C' if w<30 else 'L')
    pdf.ln()
    
    # Table Rows
    pdf.set_font('Helvetica', '', 9)
    pdf.set_text_color(30, 41, 59)
    fill = False
    
    items = inv.get('items', [])
    for idx, item in enumerate(items, 1):
        pdf.set_fill_color(241, 245, 249) if fill else pdf.set_fill_color(255, 255, 255)
        pdf.cell(col_w[0], 6, str(idx), fill=True, align='C')
        pdf.cell(col_w[1], 6, str(item['product_name'])[:32], fill=True, align='L')
        pdf.cell(col_w[2], 6, str(item.get('hsn_code','')), fill=True, align='C')
        pdf.cell(col_w[3], 6, f"{item['qty']:.0f}", fill=True, align='C')
        pdf.cell(col_w[4], 6, f"{item['price']:,.2f}", fill=True, align='R')
        pdf.cell(col_w[5], 6, f"{item.get('gst_pct',0):.0f}%", fill=True, align='C')
        pdf.cell(col_w[6], 6, f"{item['total']:,.2f}", fill=True, align='R')
        pdf.ln()
        fill = not fill
        
    pdf.ln(4)
    
    # Summary Totals Block
    y_before_sum = pdf.get_y()
    
    # QR Code Generation (Left Side)
    upi_string = f"upi://pay?pa={company.get('phone','9999999999')}@upi&pn={company.get('name','Gigglade')}&am={inv['grand_total']:.2f}&cu=INR"
    qr_img_path = os.path.join(db.UPLOADS_DIR, f"qr_{inv['id']}.png")
    try:
        qr = qrcode.make(upi_string)
        qr.save(qr_img_path)
        pdf.image(qr_img_path, x=12, y=y_before_sum, w=28)
        pdf.set_xy(12, y_before_sum + 29)
        pdf.set_font('Helvetica', 'B', 8)
        pdf.cell(40, 4, "Scan to Pay via UPI", ln=0)
    except Exception:
        pass
        
    # Totals Table (Right Side)
    pdf.set_xy(110, y_before_sum)
    pdf.set_font('Helvetica', '', 9)
    
    tot_w1, tot_w2 = 45, 45
    pdf.cell(tot_w1, 5, "Subtotal:", align='R')
    pdf.cell(tot_w2, 5, f"INR {inv.get('subtotal',0.0):,.2f}", ln=1, align='R')
    
    pdf.set_x(110)
    pdf.cell(tot_w1, 5, "Discount:", align='R')
    pdf.cell(tot_w2, 5, f"INR {inv.get('discount_amount',0.0):,.2f}", ln=1, align='R')
    
    if inv.get('cgst_amount',0) > 0:
        pdf.set_x(110)
        pdf.cell(tot_w1, 5, "CGST:", align='R')
        pdf.cell(tot_w2, 5, f"INR {inv.get('cgst_amount',0.0):,.2f}", ln=1, align='R')
        pdf.set_x(110)
        pdf.cell(tot_w1, 5, "SGST:", align='R')
        pdf.cell(tot_w2, 5, f"INR {inv.get('sgst_amount',0.0):,.2f}", ln=1, align='R')
    else:
        pdf.set_x(110)
        pdf.cell(tot_w1, 5, "IGST:", align='R')
        pdf.cell(tot_w2, 5, f"INR {inv.get('igst_amount',0.0):,.2f}", ln=1, align='R')
        
    pdf.set_x(110)
    pdf.set_font('Helvetica', 'B', 11)
    pdf.set_text_color(37, 99, 235)
    pdf.cell(tot_w1, 7, "Grand Total:", align='R')
    pdf.cell(tot_w2, 7, f"INR {inv.get('grand_total',0.0):,.2f}", ln=1, align='R')
    
    pdf.ln(10)
    
    # Signature Section
    sig_path = company.get('signature_path', '')
    if sig_path and os.path.exists(sig_path):
        try:
            pdf.set_x(140)
            pdf.image(sig_path, w=35)
        except Exception:
            pass
    pdf.set_x(140)
    pdf.set_font('Helvetica', 'B', 9)
    pdf.set_text_color(30, 41, 59)
    pdf.cell(50, 5, f"For {company.get('name','Gigglade')}", ln=1, align='C')
    pdf.set_x(140)
    pdf.set_font('Helvetica', '', 8)
    pdf.cell(50, 4, "Authorized Signatory", ln=1, align='C')
    
    output_filename = os.path.join(db.INVOICES_DIR, f"{inv['invoice_number']}.pdf")
    pdf.output(output_filename)
    return output_filename
