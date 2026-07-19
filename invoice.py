import streamlit as st
import pandas as pd
import database as db
from datetime import datetime, timedelta

def render_invoice_module():
    st.title("📄 Sales Invoice Manager")
    st.caption("Generate GST billing invoices, manage payments, track receivables, and export PDFs")
    
    tabs = st.tabs(["📑 Invoice History", "➕ Create New Invoice", "✏️ Edit / Duplicate", "🗑️ Delete Invoice"])
    invoices = db.get_all_invoices()
    customers = db.get_all_customers()
    products = db.get_all_products()
    company = db.get_company()

    # TAB 1: INVOICE HISTORY
    with tabs[0]:
        st.subheader("Invoice History & Tracking")
        c_search, c_status = st.columns([3, 1])
        with c_search:
            search_inv = st.text_input("🔍 Search by Invoice # or Customer Name:", key="search_inv_hist")
        with c_status:
            status_inv = st.selectbox("Status Filter", ["All Statuses", "Paid", "Unpaid", "Pending", "Partially Paid"])

        filtered_invoices = invoices
        if search_inv.strip():
            st_lower = search_inv.strip().lower()
            filtered_invoices = [
                i for i in filtered_invoices
                if st_lower in i['invoice_number'].lower() or st_lower in i['customer_name'].lower()
            ]
        if status_inv != "All Statuses":
            filtered_invoices = [i for i in filtered_invoices if i.get('payment_status') == status_inv]

        if filtered_invoices:
            df_inv = pd.DataFrame(filtered_invoices)
            disp_df = df_inv[['invoice_number', 'customer_name', 'invoice_date', 'due_date', 'grand_total', 'payment_status', 'payment_method']]
            disp_df.columns = ['Invoice #', 'Customer Name', 'Invoice Date', 'Due Date', 'Grand Total (₹)', 'Payment Status', 'Method']
            st.dataframe(disp_df, use_container_width=True, hide_index=True)

            st.divider()
            st.subheader("⬇️ Generate / Download PDF Invoice")
            inv_dict = {f"{i['invoice_number']} - {i['customer_name']} (₹{i['grand_total']:,.2f})": i['id'] for i in filtered_invoices}
            selected_inv_str = st.selectbox("Select Invoice to Generate PDF:", list(inv_dict.keys()))
            selected_inv_id = inv_dict[selected_inv_str]

            try:
                import pdf_generator
                pdf_path = pdf_generator.generate_invoice_pdf(selected_inv_id)
                with open(pdf_path, "rb") as pdf_file:
                    st.download_button(
                        label="📄 Download Official PDF Invoice",
                        data=pdf_file.read(),
                        file_name=f"{selected_inv_str.split(' ')[0]}.pdf",
                        mime="application/pdf",
                        type="primary",
                        use_container_width=True
                    )
            except Exception as e:
                st.error(f"Error preparing PDF invoice: {str(e)}")
        else:
            st.info("No invoices match your search query.")

    # TAB 2: CREATE NEW INVOICE
    with tabs[1]:
        st.subheader("➕ Create New Tax Invoice")
        if not customers:
            st.warning("⚠️ Please add at least one customer in Customer Directory before creating an invoice.")
            return
        if not products:
            st.warning("⚠️ Please add products in Inventory Catalog before creating an invoice.")
            return

        # Initialize session state for invoice items
        if 'invoice_items_list' not in st.session_state:
            st.session_state.invoice_items_list = []

        if 'new_invoice_number_input' not in st.session_state:
            st.session_state.new_invoice_number_input = db.generate_next_invoice_number()

        col_h1, col_h2, col_h3 = st.columns(3)
        with col_h1:
            inv_number = st.text_input("Invoice Number *", key="new_invoice_number_input")
            cust_options = {f"{c['name']} ({c['customer_id']})": c for c in customers}
            selected_cust_label = st.selectbox("Select Customer *", list(cust_options.keys()))
            cust_obj = cust_options[selected_cust_label]
        with col_h2:
            inv_date = st.date_input("Invoice Date", value=datetime.now())
            due_date = st.date_input("Due Date", value=datetime.now() + timedelta(days=15))
        with col_h3:
            pay_status = st.selectbox("Payment Status", ["Unpaid", "Paid", "Pending", "Partially Paid"])
            pay_method = st.selectbox("Payment Method", ["Cash", "UPI", "Bank Transfer", "Cheque", "Credit Card"])

        st.divider()
        st.subheader("📦 Line Items")

        # Item addition inputs
        col_i1, col_i2, col_i3, col_i4, col_i5 = st.columns([3, 1, 1, 1, 1])
        prod_options = {f"{p['name']} (Stock: {p['stock']})": p for p in products}
        with col_i1:
            sel_prod_label = st.selectbox("Select Product", list(prod_options.keys()), key="inv_add_prod")
            sel_prod = prod_options[sel_prod_label]
        with col_i2:
            item_qty = st.number_input("Qty", min_value=1.0, value=1.0, step=1.0, key="inv_add_qty")
        with col_i3:
            item_price = st.number_input("Price (₹)", min_value=0.0, value=float(sel_prod.get('price',0.0)), step=10.0, key="inv_add_price")
        with col_i4:
            item_disc = st.number_input("Disc %", min_value=0.0, max_value=100.0, value=0.0, step=1.0, key="inv_add_disc")
        with col_i5:
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("➕ Add Item", use_container_width=True):
                gst_rate = float(sel_prod.get('gst_pct', 18.0))
                base_val = item_qty * item_price * (1 - item_disc/100.0)
                tax_val = base_val * (gst_rate / 100.0)
                tot_val = base_val + tax_val
                
                st.session_state.invoice_items_list.append({
                    'product_id': sel_prod['id'],
                    'product_name': sel_prod['name'],
                    'hsn_code': sel_prod.get('hsn_code', ''),
                    'qty': item_qty,
                    'unit': sel_prod.get('unit', 'Pcs'),
                    'price': item_price,
                    'discount_pct': item_disc,
                    'gst_pct': gst_rate,
                    'tax_amount': tax_val,
                    'total': tot_val
                })
                st.rerun()

        # Display Current Added Items Table
        if st.session_state.invoice_items_list:
            items_df = pd.DataFrame(st.session_state.invoice_items_list)
            st.dataframe(items_df[['product_name', 'qty', 'unit', 'price', 'discount_pct', 'gst_pct', 'tax_amount', 'total']], use_container_width=True, hide_index=True)
            if st.button("🧹 Clear All Line Items"):
                st.session_state.invoice_items_list = []
                st.rerun()
        else:
            st.info("No items added to this invoice yet.")

        # Summary Calculations
        subtotal = sum(i['qty'] * i['price'] for i in st.session_state.invoice_items_list)
        total_discount = sum(i['qty'] * i['price'] * (i['discount_pct']/100.0) for i in st.session_state.invoice_items_list)
        net_taxable = subtotal - total_discount
        total_tax = sum(i['tax_amount'] for i in st.session_state.invoice_items_list)
        grand_total = net_taxable + total_tax

        # Determine GST Split (Intra-state vs Inter-state)
        comp_state = company.get('state', '').strip().lower()
        cust_state = cust_obj.get('state', '').strip().lower()
        
        is_interstate = (comp_state != cust_state) and bool(comp_state) and bool(cust_state)
        if is_interstate:
            igst_amount = total_tax
            cgst_amount = 0.0
            sgst_amount = 0.0
        else:
            cgst_amount = total_tax / 2.0
            sgst_amount = total_tax / 2.0
            igst_amount = 0.0

        st.divider()
        col_s1, col_s2 = st.columns([2, 1])
        with col_s1:
            terms = st.text_area("Terms & Conditions", value=db.get_setting('terms_and_conditions'), height=90)
            notes = st.text_area("Customer Notes", value="Thank you for your business!", height=70)
        with col_s2:
            st.markdown(f"""
            <div class="fintech-card">
                <div style="display:flex; justify-content: space-between; margin-bottom: 6px; font-weight: 600;"><span>Subtotal:</span><strong>₹{subtotal:,.2f}</strong></div>
                <div style="display:flex; justify-content: space-between; margin-bottom: 6px; font-weight: 600;"><span>Discount:</span><strong>₹{total_discount:,.2f}</strong></div>
                <div style="display:flex; justify-content: space-between; margin-bottom: 6px; font-weight: 600;"><span>CGST:</span><strong>₹{cgst_amount:,.2f}</strong></div>
                <div style="display:flex; justify-content: space-between; margin-bottom: 6px; font-weight: 600;"><span>SGST:</span><strong>₹{sgst_amount:,.2f}</strong></div>
                <div style="display:flex; justify-content: space-between; margin-bottom: 6px; font-weight: 600;"><span>IGST:</span><strong>₹{igst_amount:,.2f}</strong></div>
                <hr style="margin: 8px 0; border-top: 1px solid #e2e8f0;">
                <div style="display:flex; justify-content: space-between; font-size: 1.3rem; font-weight: 800; color: #2563eb;"><span>Grand Total:</span><span>₹{grand_total:,.2f}</span></div>
            </div>
            """, unsafe_allow_html=True)

        if st.button("💾 Save Invoice", type="primary", use_container_width=True):
            if not st.session_state.invoice_items_list:
                st.error("Please add at least one line item before saving invoice.")
            else:
                inv_data = {
                    'invoice_number': inv_number.strip(),
                    'customer_id': cust_obj['id'],
                    'customer_name': cust_obj['name'],
                    'invoice_date': inv_date.strftime('%Y-%m-%d'),
                    'due_date': due_date.strftime('%Y-%m-%d'),
                    'subtotal': subtotal,
                    'discount_amount': total_discount,
                    'cgst_amount': cgst_amount,
                    'sgst_amount': sgst_amount,
                    'igst_amount': igst_amount,
                    'grand_total': grand_total,
                    'payment_status': pay_status,
                    'payment_method': pay_method,
                    'terms': terms.strip(),
                    'notes': notes.strip()
                }
                try:
                    db.add_invoice(inv_data, st.session_state.invoice_items_list)
                    st.session_state.invoice_items_list = []
                    st.success(f"✅ Invoice '{inv_number}' created successfully!")
                    # Force update session state to the next number so Streamlit input refreshes
                    st.session_state.new_invoice_number_input = db.generate_next_invoice_number()
                    st.rerun()
                except Exception as e:
                    st.error(f"Failed to save invoice: {str(e)}")

    # TAB 3: EDIT / DUPLICATE INVOICE
    with tabs[2]:
        st.subheader("✏️ Edit or Duplicate Existing Invoice")
        if invoices:
            inv_options = {f"{i['invoice_number']} - {i['customer_name']} (₹{i['grand_total']:,.2f})": i for i in invoices}
            selected_edit_str = st.selectbox("Select Invoice to Modify:", list(inv_options.keys()), key="edit_inv_select")
            selected_edit_inv = inv_options[selected_edit_str]
            full_inv = db.get_invoice_by_id(selected_edit_inv['id'])

            if full_inv:
                col_ed1, col_ed2 = st.columns(2)
                with col_ed1:
                    ed_pay_status = st.selectbox("Update Payment Status", ["Unpaid", "Paid", "Pending", "Partially Paid"],
                                                 index=["Unpaid", "Paid", "Pending", "Partially Paid"].index(full_inv.get('payment_status','Unpaid')))
                with col_ed2:
                    ed_pay_method = st.selectbox("Update Payment Method", ["Cash", "UPI", "Bank Transfer", "Cheque", "Credit Card"],
                                                 index=["Cash", "UPI", "Bank Transfer", "Cheque", "Credit Card"].index(full_inv.get('payment_method','Cash')))

                if st.button("💾 Update Invoice Status", type="primary"):
                    full_inv['payment_status'] = ed_pay_status
                    full_inv['payment_method'] = ed_pay_method
                    try:
                        db.update_invoice(full_inv['id'], full_inv, full_inv.get('items', []))
                        st.success("Invoice status updated!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error updating invoice: {str(e)}")
        else:
            st.info("No invoices available.")

    # TAB 4: DELETE INVOICE
    with tabs[3]:
        st.subheader("🗑️ Delete Invoice Record")
        if invoices:
            inv_options = {f"{i['invoice_number']} - {i['customer_name']}": i for i in invoices}
            del_inv_str = st.selectbox("Select Invoice to Remove:", list(inv_options.keys()), key="del_inv_select")
            del_inv = inv_options[del_inv_str]
            
            st.warning(f"⚠️ Are you sure you want to delete invoice '{del_inv['invoice_number']}'? Product stock and customer balance will be automatically adjusted.")
            if st.button("🔴 Confirm Delete Invoice", type="primary"):
                try:
                    db.delete_invoice(del_inv['id'])
                    st.success("Invoice deleted successfully.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Failed to delete invoice: {str(e)}")
        else:
            st.info("No invoices available to delete.")
