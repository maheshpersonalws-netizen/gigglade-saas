import streamlit as st
import pandas as pd
import database as db
import re

def validate_email(email):
    if not email:
        return True
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return re.match(pattern, email) is not None

def validate_phone(phone):
    if not phone:
        return True
    pattern = r'^\+?[0-9]{10,12}$'
    return re.match(pattern, phone.replace("-", "").replace(" ", "")) is not None

def render_customer_module():
    st.title("👥 Customer Directory")
    st.caption("Manage client relationships, contact details, GSTIN, and ledger balances")
    
    tabs = st.tabs(["📋 All Customers", "➕ Add Customer", "✏️ Edit Customer", "🗑️ Delete Customer"])
    customers = db.get_all_customers()

    # TAB 1: ALL CUSTOMERS
    with tabs[0]:
        st.subheader("Customer List & Cards")
        search_term = st.text_input("🔍 Search Customer by Name, Phone, or GSTIN:", key="search_cust_input")
        
        filtered_customers = customers
        if search_term.strip():
            st_lower = search_term.strip().lower()
            filtered_customers = [
                c for c in customers
                if st_lower in c['name'].lower() or st_lower in c['customer_id'].lower()
                or st_lower in c.get('phone','').lower() or st_lower in c.get('gst_number','').lower()
            ]

        if filtered_customers:
            df_cust = pd.DataFrame(filtered_customers)
            display_df = df_cust[['customer_id', 'name', 'phone', 'email', 'gst_number', 'state', 'outstanding_balance']]
            display_df.columns = ['ID', 'Customer Name', 'Phone', 'Email', 'GSTIN', 'State', 'Balance (₹)']
            st.dataframe(display_df, use_container_width=True, hide_index=True)
            
            st.divider()
            st.subheader("💳 Customer Quick Cards")
            cols = st.columns(3)
            for idx, cust in enumerate(filtered_customers):
                with cols[idx % 3]:
                    st.markdown(f"""
                    <div class="fintech-card" style="margin-bottom: 1rem;">
                        <div class="card-name">{cust['name']}</div>
                        <div class="card-sub">ID: {cust['customer_id']} | GST: {cust.get('gst_number','N/A')}</div>
                        <div class="card-detail">📞 {cust.get('phone','N/A')}</div>
                        <div class="card-detail">✉️ {cust.get('email','N/A')}</div>
                        <div class="card-detail">📍 {cust.get('address','N/A')}, {cust.get('state','')}</div>
                        <hr style="margin: 0.6rem 0; border: 0; border-top: 1px solid rgba(255,255,255,0.1);">
                        <div style="font-size: 0.9rem; font-weight: 700; color: {'#ef4444' if cust.get('outstanding_balance',0) > 0 else '#10b981'};">
                            Outstanding Balance: ₹{cust.get('outstanding_balance', 0.0):,.2f}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
        else:
            st.info("No customers found matching your criteria.")

    # TAB 2: ADD CUSTOMER
    with tabs[1]:
        st.subheader("➕ Register New Customer")
        next_id = f"CUST-{len(customers) + 1:04d}"
        
        with st.form("add_customer_form"):
            col1, col2 = st.columns(2)
            with col1:
                customer_id = st.text_input("Customer ID *", value=next_id)
                name = st.text_input("Customer / Business Name *")
                phone = st.text_input("Phone Number")
                email = st.text_input("Email Address")
            
            with col2:
                gst_number = st.text_input("GSTIN Number")
                address = st.text_area("Billing Address", height=108)
                state = st.text_input("State", value="Karnataka")
                
            col3, col4, col5 = st.columns(3)
            with col3:
                country = st.text_input("Country", value="India")
            with col4:
                pincode = st.text_input("Pincode")
            with col5:
                outstanding_balance = st.number_input("Opening Balance (₹)", min_value=0.0, step=100.0)

            notes = st.text_area("Customer Notes")
            submit_btn = st.form_submit_button("💾 Save Customer", type="primary", use_container_width=True)

            if submit_btn:
                if not name.strip():
                    st.error("Customer Name is required.")
                elif email and not validate_email(email):
                    st.error("Please enter a valid email address.")
                elif phone and not validate_phone(phone):
                    st.error("Please enter a valid phone number.")
                else:
                    cust_data = {
                        'customer_id': customer_id.strip(),
                        'name': name.strip(),
                        'phone': phone.strip(),
                        'email': email.strip(),
                        'gst_number': gst_number.strip().upper(),
                        'address': address.strip(),
                        'state': state.strip(),
                        'country': country.strip(),
                        'pincode': pincode.strip(),
                        'outstanding_balance': outstanding_balance,
                        'notes': notes.strip()
                    }
                    try:
                        db.add_customer(cust_data)
                        st.success(f"✅ Customer '{name}' successfully added!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error saving customer: {str(e)}")

    # TAB 3: EDIT CUSTOMER
    with tabs[2]:
        st.subheader("✏️ Edit Customer Details")
        if customers:
            cust_dict = {f"{c['name']} ({c['customer_id']})": c for c in customers}
            selected_cust_name = st.selectbox("Select Customer to Edit:", list(cust_dict.keys()))
            selected_cust = cust_dict[selected_cust_name]

            with st.form("edit_customer_form"):
                col1, col2 = st.columns(2)
                with col1:
                    name = st.text_input("Customer Name *", value=selected_cust['name'])
                    phone = st.text_input("Phone Number", value=selected_cust.get('phone',''))
                    email = st.text_input("Email Address", value=selected_cust.get('email',''))
                
                with col2:
                    gst_number = st.text_input("GSTIN Number", value=selected_cust.get('gst_number',''))
                    address = st.text_area("Billing Address", value=selected_cust.get('address',''), height=108)
                    state = st.text_input("State", value=selected_cust.get('state','Karnataka'))
                    
                col3, col4, col5 = st.columns(3)
                with col3:
                    country = st.text_input("Country", value=selected_cust.get('country','India'))
                with col4:
                    pincode = st.text_input("Pincode", value=selected_cust.get('pincode',''))
                with col5:
                    outstanding_balance = st.number_input("Outstanding Balance (₹)", value=float(selected_cust.get('outstanding_balance',0.0)), step=100.0)

                notes = st.text_area("Customer Notes", value=selected_cust.get('notes',''))
                update_btn = st.form_submit_button("💾 Update Customer Details", type="primary", use_container_width=True)

                if update_btn:
                    if not name.strip():
                        st.error("Customer Name is required.")
                    else:
                        cust_data = {
                            'name': name.strip(),
                            'phone': phone.strip(),
                            'email': email.strip(),
                            'gst_number': gst_number.strip().upper(),
                            'address': address.strip(),
                            'state': state.strip(),
                            'country': country.strip(),
                            'pincode': pincode.strip(),
                            'outstanding_balance': outstanding_balance,
                            'notes': notes.strip()
                        }
                        try:
                            db.update_customer(selected_cust['id'], cust_data)
                            st.success("✅ Customer profile updated successfully!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error updating customer: {str(e)}")
        else:
            st.info("No customers available to edit.")

    # TAB 4: DELETE CUSTOMER
    with tabs[3]:
        st.subheader("🗑️ Delete Customer Record")
        if customers:
            cust_dict = {f"{c['name']} ({c['customer_id']})": c for c in customers}
            del_cust_name = st.selectbox("Select Customer to Remove:", list(cust_dict.keys()), key="del_cust_select")
            del_cust = cust_dict[del_cust_name]
            
            st.warning(f"⚠️ Are you sure you want to delete customer '{del_cust['name']}'? This action cannot be undone.")
            if st.button("🔴 Confirm Delete Customer", type="primary"):
                try:
                    db.delete_customer(del_cust['id'])
                    st.success("Customer successfully removed.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Failed to delete customer: {str(e)}")
        else:
            st.info("No customers available to delete.")
