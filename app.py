import streamlit as st
import os
import pandas as pd
import database as db
import utils

# Proactively align config.toml theme on launch
theme_val = db.get_setting('theme', 'White')
config_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".streamlit", "config.toml")
if not os.path.exists(config_path):
    utils.update_streamlit_theme(theme_val)

# Set Page Config as the very first Streamlit command
st.set_page_config(
    page_title="Gigglade Business Suite | Fintech ERP",
    page_icon="💳",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Inject Ultra-Modern 2026 SaaS Design System CSS
def inject_custom_css():
    theme = db.get_setting('theme', 'White')
    is_dark = "Dark" in theme
    
    bg_color = "#0f172a" if is_dark else "linear-gradient(135deg, #f2faf6 0%, #f9fdfb 100%)"
    text_color = "#f8fafc" if is_dark else "#0f172a"
    card_bg = "#1e293b" if is_dark else "#ffffff"
    card_border = "rgba(255,255,255,0.1)" if is_dark else "#d1fae5"
    card_title_color = "#34d399" if is_dark else "#047857"
    input_bg = "#334155" if is_dark else "#ffffff"
    input_text = "#f8fafc" if is_dark else "#0f172a"
    input_border = "#475569" if is_dark else "#a7f3d0"

    st.markdown(f"""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');
        
        html, body, p, div, h1, h2, h3, h4, h5, h6, label, input, button, select, textarea {{
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        }}
        
        /* Clean position & styling for sidebar collapse/de-expand button */
        [data-testid="stSidebarCollapseButton"], [data-testid="stSidebarCollapseButton"] button {{
            background: transparent !important;
            border: 1px solid rgba(255, 255, 255, 0.1) !important;
            border-radius: 8px !important;
            color: #94a3b8 !important;
            box-shadow: none !important;
            margin-top: 4px !important;
        }}
        [data-testid="stSidebarCollapseButton"] button:hover {{
            background: rgba(255, 255, 255, 0.1) !important;
            color: #ffffff !important;
        }}
        
        .stApp {{
            background: {bg_color} !important;
        }}
        
        /* Main Container Padding */
        .block-container {{
            padding-top: 2rem !important;
            padding-bottom: 3rem !important;
            max-width: 1300px;
        }}
        
        /* Header Typography */
        h1 {{
            font-weight: 800 !important;
            letter-spacing: -1px !important;
            color: {text_color} !important;
            margin-bottom: 0.2rem !important;
        }}
        
        h2, h3 {{
            font-weight: 700 !important;
            color: {text_color} !important;
            letter-spacing: -0.5px !important;
        }}
        
        /* Sidebar Styling */
        [data-testid="stSidebar"] {{
            background: linear-gradient(180deg, #0f172a 0%, #1e293b 100%) !important;
            border-right: 1px solid rgba(255, 255, 255, 0.08) !important;
        }}
        
        [data-testid="stSidebar"] * {{
            color: #f8fafc !important;
        }}
        
        .sidebar-header {{
            padding: 1.5rem 1rem 1rem 1rem;
            text-align: center;
            background: rgba(255, 255, 255, 0.03);
            border-bottom: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 12px;
            margin-bottom: 1.5rem;
            backdrop-filter: blur(10px);
        }}
        
        .sidebar-brand {{
            font-size: 1.35rem;
            font-weight: 800;
            background: linear-gradient(135deg, #10b981 0%, #059669 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            letter-spacing: -0.5px;
        }}
        
        .sidebar-tagline {{
            font-size: 0.75rem;
            color: #94a3b8 !important;
            font-weight: 600;
            margin-top: 2px;
            text-transform: uppercase;
            letter-spacing: 1px;
        }}

        /* Metric Cards */
        .fintech-card {{
            background: {card_bg} !important;
            border: 1px solid {card_border} !important;
            border-radius: 16px;
            padding: 1.4rem;
            box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.05);
            transition: all 0.3s ease;
            position: relative;
            overflow: hidden;
        }}
        .fintech-card:hover {{
            transform: translateY(-4px);
            box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1);
        }}
        .fintech-title {{
            font-size: 0.8rem;
            font-weight: 700;
            color: {card_title_color} !important;
            text-transform: uppercase;
            letter-spacing: 0.8px;
            margin-bottom: 0.5rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}
        .fintech-value {{
            font-size: 1.85rem;
            font-weight: 800;
            color: {text_color} !important;
            letter-spacing: -0.5px;
        }}
        .fintech-badge {{
            background: rgba(16, 185, 129, 0.12);
            color: #10b981;
            padding: 2px 8px;
            border-radius: 12px;
            font-size: 0.75rem;
            font-weight: 700;
        }}
        .card-name {{
            font-size: 1.15rem;
            font-weight: 800;
            color: {text_color} !important;
        }}
        .card-sub {{
            font-size: 0.82rem;
            color: {card_title_color} !important;
            margin-bottom: 0.4rem;
            font-weight: 600;
        }}
        .card-detail {{
            font-size: 0.85rem;
            color: {text_color} !important;
            font-weight: 500;
            opacity: 0.9;
        }}
        
        /* Modern Tabs Pill Styling */
        [data-baseweb="tab-list"] {{
            background-color: {"#334155" if is_dark else "#e2e8f0"} !important;
            padding: 5px !important;
            border-radius: 14px !important;
            gap: 4px !important;
            margin-bottom: 1.5rem !important;
        }}
        [data-baseweb="tab"] {{
            border-radius: 10px !important;
            padding: 8px 18px !important;
            font-weight: 600 !important;
            color: {"#94a3b8" if is_dark else "#475569"} !important;
            border: none !important;
            transition: all 0.2s ease !important;
        }}
        [data-baseweb="tab"][aria-selected="true"] {{
            background-color: {card_bg} !important;
            color: {"#34d399" if is_dark else "#10b981"} !important;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1) !important;
        }}

        /* Input Fields & Selectboxes */
        .stTextInput input, .stSelectbox select, .stNumberInput input, .stTextArea textarea {{
            border-radius: 10px !important;
            border: 1.5px solid {input_border} !important;
            padding: 0.65rem 0.9rem !important;
            font-weight: 500 !important;
            background-color: {input_bg} !important;
            color: {input_text} !important;
            transition: all 0.2s ease !important;
        }}

        /* Buttons Styling */
        .stButton>button {{
            border-radius: 10px !important;
            font-weight: 700 !important;
            padding: 0.6rem 1.4rem !important;
            border: none !important;
            transition: all 0.25s ease !important;
        }}
        .stButton>button[kind="primary"] {{
            background: linear-gradient(135deg, #10b981 0%, #059669 100%) !important;
            color: white !important;
        }}
        
        /* Dataframes & Tables */
        [data-testid="stDataFrame"] {{
            border: 1px solid {card_border} !important;
            border-radius: 14px !important;
            overflow: hidden !important;
            background: {card_bg} !important;
        }}
        
        /* Global Search Cards */
        .search-res-card {{
            background: {card_bg} !important;
            color: {text_color} !important;
            padding: 1.2rem;
            border-radius: 12px;
            border-left: 5px solid #10b981;
            margin-bottom: 0.85rem;
        }}
    </style>
    """, unsafe_allow_html=True)

def render_global_search():
    st.title("🔍 Global Search")
    st.caption("Search across Customers, Products, Invoices, and Expenses")
    
    query = st.text_input("Enter keywords (Name, ID, Category, Phone, Vendor, etc.):", key="global_search_input")
    if query.strip():
        q = query.strip().lower()
        st.divider()
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("👥 Customers")
            customers = db.get_all_customers()
            cust_matches = [c for c in customers if q in c['name'].lower() or q in c['customer_id'].lower() or q in c.get('phone','').lower() or q in c.get('email','').lower()]
            if cust_matches:
                for c in cust_matches:
                    st.markdown(f"""
                    <div class="search-res-card">
                        <strong>{c['name']}</strong> ({c['customer_id']})<br>
                        <small>📞 {c.get('phone','N/A')} | ✉️ {c.get('email','N/A')}</small><br>
                        <small>Outstanding: ₹{c.get('outstanding_balance',0.0):,.2f}</small>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("No matching customers found.")
                
        with col2:
            st.subheader("📦 Products")
            products = db.get_all_products()
            prod_matches = [p for p in products if q in p['name'].lower() or q in p['product_id'].lower() or q in p.get('category','').lower() or q in p.get('sku','').lower()]
            if prod_matches:
                for p in prod_matches:
                    st.markdown(f"""
                    <div class="search-res-card" style="border-left-color: #10b981;">
                        <strong>{p['name']}</strong> ({p['product_id']})<br>
                        <small>Category: {p.get('category','N/A')} | SKU: {p.get('sku','N/A')}</small><br>
                        <small>Price: ₹{p.get('price',0.0):,.2f} | Stock: {p.get('stock',0)} ({p.get('status','In Stock')})</small>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("No matching products found.")

        col3, col4 = st.columns(2)
        with col3:
            st.subheader("📄 Invoices")
            invoices = db.get_all_invoices()
            inv_matches = [i for i in invoices if q in i['invoice_number'].lower() or q in i['customer_name'].lower() or q in i.get('payment_status','').lower()]
            if inv_matches:
                for i in inv_matches:
                    st.markdown(f"""
                    <div class="search-res-card" style="border-left-color: #f59e0b;">
                        <strong>{i['invoice_number']}</strong> - {i['customer_name']}<br>
                        <small>Date: {i['invoice_date']} | Status: {i.get('payment_status','Unpaid')}</small><br>
                        <small>Total: ₹{i.get('grand_total',0.0):,.2f}</small>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("No matching invoices found.")
                
        with col4:
            st.subheader("💸 Expenses")
            expenses = db.get_all_expenses()
            exp_matches = [e for e in expenses if q in e['expense_id'].lower() or q in e['category'].lower() or q in e.get('vendor_name','').lower()]
            if exp_matches:
                for e in exp_matches:
                    st.markdown(f"""
                    <div class="search-res-card" style="border-left-color: #ef4444;">
                        <strong>{e['expense_id']}</strong> - {e['category']}<br>
                        <small>Vendor: {e.get('vendor_name','N/A')} | Date: {e['expense_date']}</small><br>
                        <small>Amount: ₹{e.get('amount',0.0):,.2f}</small>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("No matching expenses found.")

def main():
    inject_custom_css()
    db.init_db()

    company_info = db.get_company()
    company_name = company_info.get('name', 'Gigglade Enterprises')

    with st.sidebar:
        st.markdown(f"""
        <div class="sidebar-header">
            <div class="sidebar-brand">💳 {company_name}</div>
            <div class="sidebar-tagline">FINTECH BUSINESS SUITE</div>
        </div>
        """, unsafe_allow_html=True)
        
        navigation_options = [
            "📊 Executive Dashboard",
            "📄 Sales Invoices",
            "👥 CRM Customers",
            "📦 Inventory Products",
            "💸 Expense Management",
            "📈 Financial Reports",
            "🔍 Global Search",
            "🏢 Company Profile",
            "⚙️ Settings"
        ]
        
        selected_page = st.radio("Navigation", navigation_options, label_visibility="collapsed")
        st.divider()
        st.caption("© 2026 Gigglade Fintech Corp")

    import importlib
    importlib.reload(db)
    try:
        if selected_page == "📊 Executive Dashboard":
            import dashboard
            importlib.reload(dashboard)
            dashboard.render_dashboard()
        elif selected_page == "📄 Sales Invoices":
            import invoice
            importlib.reload(invoice)
            invoice.render_invoice_module()
        elif selected_page == "👥 CRM Customers":
            import customer
            importlib.reload(customer)
            customer.render_customer_module()
        elif selected_page == "📦 Inventory Products":
            import product
            importlib.reload(product)
            product.render_product_module()
        elif selected_page == "💸 Expense Management":
            import expense
            importlib.reload(expense)
            expense.render_expense_module()
        elif selected_page == "📈 Financial Reports":
            import reports
            importlib.reload(reports)
            reports.render_reports_module()
        elif selected_page == "🔍 Global Search":
            render_global_search()
        elif selected_page == "🏢 Company Profile":
            import company
            importlib.reload(company)
            company.render_company_module()
        elif selected_page == "⚙️ Settings":
            import settings
            importlib.reload(settings)
            settings.render_settings_module()
    except Exception as e:
        st.error(f"⚠️ An error occurred while loading module: {str(e)}")

if __name__ == "__main__":
    main()
