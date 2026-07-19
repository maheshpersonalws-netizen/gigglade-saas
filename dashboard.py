import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import database as db
from datetime import datetime

def render_dashboard():
    st.title("📊 Executive Dashboard")
    st.caption("Real-time operational insights and financial performance overview")
    
    # Fetch Database Entities
    invoices = db.get_all_invoices()
    expenses = db.get_all_expenses()
    customers = db.get_all_customers()
    products = db.get_all_products()
    
    df_inv = pd.DataFrame(invoices) if invoices else pd.DataFrame()
    df_exp = pd.DataFrame(expenses) if expenses else pd.DataFrame()
    
    total_revenue = df_inv['grand_total'].sum() if not df_inv.empty else 0.0
    paid_revenue = df_inv[df_inv['payment_status'] == 'Paid']['grand_total'].sum() if not df_inv.empty and 'payment_status' in df_inv.columns else 0.0
    pending_revenue = total_revenue - paid_revenue
    
    total_expenses = df_exp['amount'].sum() if not df_exp.empty else 0.0
    net_profit = total_revenue - total_expenses
    profit_margin = (net_profit / total_revenue * 100) if total_revenue > 0 else 0.0
    
    total_invoices_cnt = len(invoices)
    total_customers_cnt = len(customers)
    total_products_cnt = len(products)

    # Row 1: KPI Cards
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f"""
        <div class="fintech-card">
            <div class="fintech-title">💰 TOTAL REVENUE</div>
            <div class="fintech-value">₹{total_revenue:,.2f}</div>
            <div style="font-size: 0.8rem; font-weight: 600; color: #64748b;">
                <span style="color: #10b981;">Paid: ₹{paid_revenue:,.2f}</span> | <span style="color: #ef4444;">Pending: ₹{pending_revenue:,.2f}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
    with c2:
        st.markdown(f"""
        <div class="fintech-card">
            <div class="fintech-title">💸 TOTAL EXPENSES</div>
            <div class="fintech-value" style="color: #ef4444;">₹{total_expenses:,.2f}</div>
            <div style="font-size: 0.8rem; font-weight: 600; color: #64748b;">Logged operational costs</div>
        </div>
        """, unsafe_allow_html=True)
        
    with c3:
        profit_color = "#10b981" if net_profit >= 0 else "#ef4444"
        st.markdown(f"""
        <div class="fintech-card">
            <div class="fintech-title">📈 NET PROFIT</div>
            <div class="fintech-value" style="color: {profit_color};">₹{net_profit:,.2f}</div>
            <div style="font-size: 0.8rem; font-weight: 600; color: #64748b;">Revenue minus Expenses</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Row 2: Secondary KPI Cards
    c4, c5, c6 = st.columns(3)
    with c4:
        st.markdown(f"""
        <div class="fintech-card">
            <div class="fintech-title">📄 TOTAL INVOICES</div>
            <div class="fintech-value">{total_invoices_cnt}</div>
            <div style="font-size: 0.8rem; font-weight: 600; color: #10b981;">Sales transactions created</div>
        </div>
        """, unsafe_allow_html=True)
        
    with c5:
        st.markdown(f"""
        <div class="fintech-card">
            <div class="fintech-title">👥 ACTIVE CUSTOMERS</div>
            <div class="fintech-value">{total_customers_cnt}</div>
            <div style="font-size: 0.8rem; font-weight: 600; color: #059669;">Registered client directory</div>
        </div>
        """, unsafe_allow_html=True)
        
    with c6:
        st.markdown(f"""
        <div class="fintech-card">
            <div class="fintech-title">📦 TOTAL PRODUCTS</div>
            <div class="fintech-value">{total_products_cnt}</div>
            <div style="font-size: 0.8rem; font-weight: 600; color: #f59e0b;">Inventory items cataloged</div>
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    # Visual Analytics Section
    chart_theme = dict(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(family="Plus Jakarta Sans", size=12, color="#475569"),
        margin=dict(l=10, r=10, t=30, b=10)
    )

    col_chart1, col_chart2 = st.columns(2)
    with col_chart1:
        st.subheader("📊 Revenue vs Expenses Trend")
        if not df_inv.empty or not df_exp.empty:
            inv_monthly = pd.DataFrame()
            exp_monthly = pd.DataFrame()
            
            if not df_inv.empty:
                df_inv['Month'] = pd.to_datetime(df_inv['invoice_date']).dt.strftime('%Y-%m')
                inv_monthly = df_inv.groupby('Month')['grand_total'].sum().reset_index().rename(columns={'grand_total': 'Revenue'})
                
            if not df_exp.empty:
                df_exp['Month'] = pd.to_datetime(df_exp['expense_date']).dt.strftime('%Y-%m')
                exp_monthly = df_exp.groupby('Month')['amount'].sum().reset_index().rename(columns={'amount': 'Expenses'})
                
            if not inv_monthly.empty and not exp_monthly.empty:
                df_trend = pd.merge(inv_monthly, exp_monthly, on='Month', how='outer').fillna(0.0).sort_values('Month')
            elif not inv_monthly.empty:
                df_trend = inv_monthly
                df_trend['Expenses'] = 0.0
            else:
                df_trend = exp_monthly
                df_trend['Revenue'] = 0.0

            fig = go.Figure()
            fig.add_trace(go.Bar(x=df_trend['Month'], y=df_trend.get('Revenue', [0]), name='Revenue', marker_color='#10b981'))
            fig.add_trace(go.Bar(x=df_trend['Month'], y=df_trend.get('Expenses', [0]), name='Expenses', marker_color='#ef4444'))
            fig.update_layout(
                barmode='group',
                template='plotly_white',
                **chart_theme,
                height=340,
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No transaction data available for visual trends.")

    with col_chart2:
        st.subheader("🏷️ Expenses Breakdown by Category")
        if not df_exp.empty:
            exp_cat = df_exp.groupby('category')['amount'].sum().reset_index()
            fig_pie = px.pie(exp_cat, values='amount', names='category', hole=0.55, color_discrete_sequence=['#10b981', '#059669', '#34d399', '#f59e0b', '#ec4899', '#8b5cf6', '#06b6d4'])
            fig_pie.update_layout(**chart_theme, height=340)
            st.plotly_chart(fig_pie, use_container_width=True)
        else:
            st.info("No expense records logged yet.")

    st.divider()

    # Recent Transactions Tables
    col_t1, col_t2 = st.columns(2)
    with col_t1:
        st.subheader("📑 Recent Invoices")
        if not df_inv.empty:
            recent_inv = df_inv[['invoice_number', 'customer_name', 'grand_total', 'payment_status']].head(5)
            recent_inv.columns = ['Invoice #', 'Customer', 'Amount (₹)', 'Status']
            st.dataframe(recent_inv, use_container_width=True, hide_index=True)
        else:
            st.info("No invoices created yet.")

    with col_t2:
        st.subheader("💸 Recent Expenses")
        if not df_exp.empty:
            recent_exp = df_exp[['expense_id', 'category', 'vendor_name', 'amount']].head(5)
            recent_exp.columns = ['ID', 'Category', 'Vendor', 'Amount (₹)']
            st.dataframe(recent_exp, use_container_width=True, hide_index=True)
        else:
            st.info("No expense logs recorded yet.")
