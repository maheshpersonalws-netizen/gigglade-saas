import streamlit as st
import database as db
import shutil
import os
from datetime import datetime

def render_settings_module():
    st.title("⚙️ System Settings & Preferences")
    st.caption("Configure application preferences, default invoicing policies, and database backup routines")
    
    tabs = st.tabs(["⚙️ General Preferences", "💾 Database Maintenance"])

    # TAB 1: GENERAL PREFERENCES
    with tabs[0]:
        st.subheader("⚙️ System Preferences")
        with st.form("general_settings_form"):
            curr_theme = db.get_setting('theme', 'White')
            theme_choice = st.selectbox(
                "UI Theme Mode",
                ["☀️ Light Mint", "🌙 Dark Emerald"],
                index=0 if curr_theme == 'White' else 1
            )
            curr_budget = db.get_setting('monthly_budget_limit', '50000')
            budget_limit = st.number_input("Monthly Expense Budget Limit (₹)", value=float(curr_budget), min_value=0.0, step=1000.0)
            
            save_gen = st.form_submit_button("💾 Save General Settings", type="primary")
            if save_gen:
                chosen_theme = "White" if "Light" in theme_choice else "Dark"
                db.set_setting('theme', chosen_theme)
                import utils
                utils.update_streamlit_theme(chosen_theme)
                db.set_setting('monthly_budget_limit', str(budget_limit))
                st.success("✅ General settings saved successfully! Theme updated.")
                st.rerun()

    # TAB 2: DATABASE MAINTENANCE
    with tabs[1]:
        st.subheader("💾 Database Backup & Restore")
        st.caption("Manage SQLite database backups to safeguard your business data")
        
        col_db1, col_db2 = st.columns(2)
        
        with col_db1:
            st.markdown("### 📥 Backup & Export Database")
            st.write("Download an immediate snapshot copy of your current `business.db` database.")
            
            if os.path.exists(db.DB_PATH):
                with open(db.DB_PATH, "rb") as db_file:
                    backup_filename = f"business_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
                    st.download_button(
                        label="💾 Download Database Snapshot (.db)",
                        data=db_file,
                        file_name=backup_filename,
                        mime="application/x-sqlite3",
                        use_container_width=True
                    )
                    
        with col_db2:
            st.markdown("### 📤 Restore Database Snapshot")
            st.warning("⚠️ Restoring a database file will overwrite your current live database! Please proceed with caution.")
            
            uploaded_db = st.file_uploader("Upload `.db` File to Restore", type=['db', 'sqlite', 'sqlite3'], key="restore_db_uploader")
            if uploaded_db is not None:
                if st.button("🔴 Confirm Database Restore", type="primary", use_container_width=True):
                    try:
                        # Create backup of current before overwriting
                        backup_copy = os.path.join(db.DB_DIR, f"pre_restore_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db")
                        shutil.copy2(db.DB_PATH, backup_copy)
                        
                        # Replace live DB
                        with open(db.DB_PATH, "wb") as f:
                            f.write(uploaded_db.getbuffer())
                        st.success("✅ Database successfully restored! Reloading application...")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Failed to restore database: {str(e)}")
