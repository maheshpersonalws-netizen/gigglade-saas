import streamlit as st
import pandas as pd
import database as db
import os
from datetime import datetime

EXPENSE_CATEGORIES = [
    "Office Rent", "Electricity & Utilities", "Salaries & Wages",
    "Marketing & Ads", "Travel & Conveyance", "Office Supplies",
    "Software & Subscriptions", "Maintenance & Repairs", "Taxes & Licenses", "Miscellaneous"
]

def render_expense_module():
    st.title("💸 Expense Management & Tracking")
    st.caption("Track operational expenditures, log vendor receipts, and monitor budget thresholds")
    
    tabs = st.tabs(["📋 Expense History", "➕ Log Expense", "✏️ Edit Expense", "📊 Budget & Analytics", "🗑️ Delete Expense"])
    expenses = db.get_all_expenses()
    budget_limit = float(db.get_setting('monthly_budget_limit', '50000'))

    # Budget Alert Banner
    df_exp = pd.DataFrame(expenses) if expenses else pd.DataFrame()
    if not df_exp.empty:
        current_month = datetime.now().strftime('%Y-%m')
        df_exp['Month'] = pd.to_datetime(df_exp['expense_date']).dt.strftime('%Y-%m')
        this_month_total = df_exp[df_exp['Month'] == current_month]['amount'].sum()
        
        if this_month_total > budget_limit:
            st.error(f"🚨 **BUDGET ALERT!** Current month expenses (₹{this_month_total:,.2f}) have exceeded your configured limit of ₹{budget_limit:,.2f}!")
        elif this_month_total > (budget_limit * 0.85):
            st.warning(f"⚠️ **BUDGET WARNING:** Current month expenses (₹{this_month_total:,.2f}) are near your limit of ₹{budget_limit:,.2f} (85%+ used).")

    # TAB 1: EXPENSE HISTORY
    with tabs[0]:
        st.subheader("Logged Expenses Directory")
        c_search, c_cat = st.columns([3, 1])
        with c_search:
            search_exp = st.text_input("🔍 Search by ID, Vendor, or Category:", key="search_exp_input")
        with c_cat:
            cat_filter = st.selectbox("Category Filter", ["All Categories"] + EXPENSE_CATEGORIES)

        filtered_exp = expenses
        if search_exp.strip():
            st_lower = search_exp.strip().lower()
            filtered_exp = [
                e for e in filtered_exp
                if st_lower in e['expense_id'].lower() or st_lower in e['category'].lower() or st_lower in e.get('vendor_name','').lower()
            ]
        if cat_filter != "All Categories":
            filtered_exp = [e for e in filtered_exp if e.get('category') == cat_filter]

        if filtered_exp:
            df_disp = pd.DataFrame(filtered_exp)[['expense_id', 'expense_date', 'category', 'vendor_name', 'amount', 'payment_mode', 'notes']]
            df_disp.columns = ['ID', 'Date', 'Category', 'Vendor', 'Amount (₹)', 'Payment Mode', 'Notes']
            st.dataframe(df_disp, use_container_width=True, hide_index=True)
            
            # Export options
            col_ex1, col_ex2 = st.columns(2)
            with col_ex1:
                csv_data = df_disp.to_csv(index=False).encode('utf-8')
                st.download_button("📥 Export Expenses to CSV", data=csv_data, file_name="expenses_export.csv", mime="text/csv", use_container_width=True)
        else:
            st.info("No expense records found matching your criteria.")

    # TAB 2: LOG EXPENSE
    with tabs[1]:
        st.subheader("➕ Log New Expenditure")
        next_id = db.generate_next_expense_id()
        
        with st.form("add_expense_form"):
            col1, col2 = st.columns(2)
            with col1:
                expense_id = st.text_input("Expense ID *", value=next_id)
                category = st.selectbox("Category *", EXPENSE_CATEGORIES)
                vendor_name = st.text_input("Vendor / Payee Name")
            
            with col2:
                amount = st.number_input("Amount Paid (₹) *", min_value=0.0, step=100.0)
                expense_date = st.date_input("Expense Date", value=datetime.now())
                payment_mode = st.selectbox("Payment Mode", ["Cash", "UPI", "Bank Transfer", "Credit Card", "Cheque"])

            notes = st.text_area("Expense Description / Notes")
            receipt_file = st.file_uploader("Upload Bill / Receipt (JPG, PNG, PDF)", type=['jpg', 'jpeg', 'png', 'pdf'])
            submit_btn = st.form_submit_button("💾 Record Expense", type="primary", use_container_width=True)

            if submit_btn:
                if amount <= 0:
                    st.error("Expense amount must be greater than 0.")
                else:
                    receipt_path = ""
                    if receipt_file is not None:
                        rec_filename = f"rec_{expense_id.strip()}_{receipt_file.name}"
                        full_rec_path = os.path.join(db.RECEIPTS_DIR, rec_filename)
                        with open(full_rec_path, "wb") as f:
                            f.write(receipt_file.getbuffer())
                        receipt_path = full_rec_path

                    exp_data = {
                        'expense_id': expense_id.strip(),
                        'category': category,
                        'vendor_name': vendor_name.strip(),
                        'amount': amount,
                        'expense_date': expense_date.strftime('%Y-%m-%d'),
                        'payment_mode': payment_mode,
                        'receipt_path': receipt_path,
                        'notes': notes.strip()
                    }
                    try:
                        db.add_expense(exp_data)
                        st.success(f"✅ Expense of ₹{amount:,.2f} recorded under '{category}'!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error logging expense: {str(e)}")

    # TAB 3: EDIT EXPENSE
    with tabs[2]:
        st.subheader("✏️ Edit Expense Record")
        if expenses:
            exp_dict = {f"{e['expense_id']} - {e['category']} (₹{e['amount']:,.2f})": e for e in expenses}
            selected_exp_str = st.selectbox("Select Expense to Edit:", list(exp_dict.keys()), key="edit_exp_select")
            selected_exp = exp_dict[selected_exp_str]
            
            with st.form("edit_expense_form"):
                col1, col2 = st.columns(2)
                with col1:
                    category = st.selectbox("Category *", EXPENSE_CATEGORIES, index=EXPENSE_CATEGORIES.index(selected_exp['category']) if selected_exp['category'] in EXPENSE_CATEGORIES else 0)
                    vendor_name = st.text_input("Vendor / Payee Name", value=selected_exp.get('vendor_name', ''))
                with col2:
                    amount = st.number_input("Amount Paid (₹) *", min_value=0.0, value=float(selected_exp['amount']), step=100.0)
                    curr_date = datetime.strptime(selected_exp['expense_date'], '%Y-%m-%d')
                    expense_date = st.date_input("Expense Date", value=curr_date)
                    payment_mode = st.selectbox(
                        "Payment Mode", 
                        ["Cash", "UPI", "Bank Transfer", "Credit Card", "Cheque"], 
                        index=["Cash", "UPI", "Bank Transfer", "Credit Card", "Cheque"].index(selected_exp.get('payment_mode', 'Cash')) if selected_exp.get('payment_mode', 'Cash') in ["Cash", "UPI", "Bank Transfer", "Credit Card", "Cheque"] else 0
                    )
                
                notes = st.text_area("Expense Description / Notes", value=selected_exp.get('notes', ''))
                
                existing_receipt = selected_exp.get('receipt_path', '')
                if existing_receipt and os.path.exists(existing_receipt):
                    st.info(f"📂 Current receipt: {os.path.basename(existing_receipt)}")
                edit_receipt_file = st.file_uploader("Upload New Bill / Receipt to Replace", type=['jpg', 'jpeg', 'png', 'pdf'], key="edit_exp_rec")
                
                update_btn = st.form_submit_button("💾 Update Expense Details", type="primary", use_container_width=True)
                
                if update_btn:
                    if amount <= 0:
                        st.error("Expense amount must be greater than 0.")
                    else:
                        receipt_path = existing_receipt
                        if edit_receipt_file is not None:
                            rec_filename = f"rec_{selected_exp['expense_id'].strip()}_{edit_receipt_file.name}"
                            full_rec_path = os.path.join(db.RECEIPTS_DIR, rec_filename)
                            with open(full_rec_path, "wb") as f:
                                f.write(edit_receipt_file.getbuffer())
                            receipt_path = full_rec_path
                            
                        exp_data = {
                            'category': category,
                            'vendor_name': vendor_name.strip(),
                            'amount': amount,
                            'expense_date': expense_date.strftime('%Y-%m-%d'),
                            'payment_mode': payment_mode,
                            'receipt_path': receipt_path,
                            'notes': notes.strip()
                        }
                        try:
                            db.update_expense(selected_exp['id'], exp_data)
                            st.success("✅ Expense record updated successfully!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error updating expense: {str(e)}")
        else:
            st.info("No expenses available to edit.")

    # TAB 4: BUDGET & ANALYTICS
    with tabs[3]:
        st.subheader("📊 Expense Analytics & Budget Overview")
        if not df_exp.empty:
            col_b1, col_b2 = st.columns(2)
            with col_b1:
                st.write("**Expenditure by Category**")
                cat_sum = df_exp.groupby('category')['amount'].sum().reset_index()
                st.dataframe(cat_sum, use_container_width=True, hide_index=True)
            with col_b2:
                st.write("**Expenditure by Payment Mode**")
                mode_sum = df_exp.groupby('payment_mode')['amount'].sum().reset_index()
                st.dataframe(mode_sum, use_container_width=True, hide_index=True)
        else:
            st.info("No expense data available for analytics.")

    # TAB 5: DELETE EXPENSE
    with tabs[4]:
        st.subheader("🗑️ Delete Expense Record")
        if expenses:
            exp_dict = {f"{e['expense_id']} - {e['category']} (₹{e['amount']:,.2f})": e for e in expenses}
            del_exp_str = st.selectbox("Select Expense to Delete:", list(exp_dict.keys()), key="del_exp_select")
            del_exp = exp_dict[del_exp_str]
            
            st.warning(f"⚠️ Are you sure you want to delete expense record '{del_exp['expense_id']}'?")
            if st.button("🔴 Confirm Delete Expense", type="primary"):
                try:
                    db.delete_expense(del_exp['id'])
                    st.success("Expense record deleted.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Failed to delete expense: {str(e)}")
        else:
            st.info("No expenses available to delete.")
