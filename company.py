import streamlit as st
import os
import database as db
from PIL import Image

def render_company_module():
    st.title("🏢 Company Profile")
    st.caption("Manage your business details, tax IDs, logo, and digital signature for invoices")
    
    company_data = db.get_company()
    
    with st.form("company_profile_form"):
        st.subheader("📋 General Information")
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Company Name *", value=company_data.get('name', ''))
            owner = st.text_input("Owner / Managing Director", value=company_data.get('owner', ''))
            phone = st.text_input("Phone Number", value=company_data.get('phone', ''))
            email = st.text_input("Email Address", value=company_data.get('email', ''))
            website = st.text_input("Website URL", value=company_data.get('website', ''))
        
        with col2:
            gst_number = st.text_input("GST Number (GSTIN)", value=company_data.get('gst_number', ''))
            pan_number = st.text_input("PAN Number", value=company_data.get('pan_number', ''))
            address = st.text_area("Registered Address", value=company_data.get('address', ''), height=110)
            
        col3, col4, col5 = st.columns(3)
        with col3:
            state = st.text_input("State", value=company_data.get('state', 'Karnataka'))
        with col4:
            country = st.text_input("Country", value=company_data.get('country', 'India'))
        with col5:
            pincode = st.text_input("Pincode", value=company_data.get('pincode', ''))

        st.divider()
        st.subheader("🖼️ Media Assets")
        col_m1, col_m2 = st.columns(2)
        
        logo_path = company_data.get('logo_path', '')
        signature_path = company_data.get('signature_path', '')

        with col_m1:
            st.write("**Company Logo**")
            if logo_path and os.path.exists(logo_path):
                st.image(logo_path, width=150)
            uploaded_logo = st.file_uploader("Upload New Logo (PNG/JPG)", type=['png', 'jpg', 'jpeg'], key="company_logo")

        with col_m2:
            st.write("**Digital Signature**")
            if signature_path and os.path.exists(signature_path):
                st.image(signature_path, width=150)
            uploaded_sig = st.file_uploader("Upload New Signature (PNG/JPG)", type=['png', 'jpg', 'jpeg'], key="company_sig")

        st.markdown("<br>", unsafe_allow_html=True)
        submit_btn = st.form_submit_button("💾 Save Company Profile", type="primary", use_container_width=True)

        if submit_btn:
            if not name.strip():
                st.error("Company Name is required.")
                return

            # Save Logo file if uploaded
            if uploaded_logo is not None:
                logo_filename = f"logo_{uploaded_logo.name}"
                full_logo_path = os.path.join(db.LOGOS_DIR, logo_filename)
                with open(full_logo_path, "wb") as f:
                    f.write(uploaded_logo.getbuffer())
                logo_path = full_logo_path

            # Save Signature file if uploaded
            if uploaded_sig is not None:
                sig_filename = f"sig_{uploaded_sig.name}"
                full_sig_path = os.path.join(db.SIGNATURES_DIR, sig_filename)
                with open(full_sig_path, "wb") as f:
                    f.write(uploaded_sig.getbuffer())
                signature_path = full_sig_path

            updated_data = {
                'name': name.strip(),
                'owner': owner.strip(),
                'gst_number': gst_number.strip().upper(),
                'pan_number': pan_number.strip().upper(),
                'phone': phone.strip(),
                'email': email.strip(),
                'website': website.strip(),
                'address': address.strip(),
                'state': state.strip(),
                'country': country.strip(),
                'pincode': pincode.strip(),
                'logo_path': logo_path,
                'signature_path': signature_path
            }

            try:
                db.update_company(updated_data)
                st.success("✅ Company profile successfully updated!")
                st.rerun()
            except Exception as e:
                st.error(f"Failed to update company profile: {str(e)}")
