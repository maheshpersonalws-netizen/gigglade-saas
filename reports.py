import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import database as db
from datetime import datetime

def render_reports_module():
    st.title("📊 PowerBI Business Intelligence & Reports")
    st.caption("Interactive visual analytics, financial performance dashboards, and exportable reports")
    
    tabs = st.tabs([
        "📈 Sales Intelligence", 
        "💸 Expense Analytics", 
        "⚖️ Executive P&L Dashboard", 
        "🏛️ GST Tax Filing", 
        "👥 Customer Intelligence", 
        "📦 Product Analytics"
    ])
    
    invoices = db.get_all_invoices()
    expenses = db.get_all_expenses()
    customers = db.get_all_customers()
    products = db.get_all_products()

    df_inv = pd.DataFrame(invoices) if invoices else pd.DataFrame()
    df_exp = pd.DataFrame(expenses) if expenses else pd.DataFrame()
    df_cust = pd.DataFrame(customers) if customers else pd.DataFrame()
    df_prod = pd.DataFrame(products) if products else pd.DataFrame()

    # Shared Chart Layout Helper
    chart_theme = dict(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(family="Plus Jakarta Sans", size=12, color="#475569"),
        margin=dict(l=10, r=10, t=35, b=10)
    )

    # TAB 1: SALES INTELLIGENCE
    with tabs[0]:
        st.subheader("📈 Sales Revenue Analytics")
        if not df_inv.empty:
            df_inv['invoice_date_dt'] = pd.to_datetime(df_inv['invoice_date'])
            
            # KPI Cards
            c1, c2, c3, c4 = st.columns(4)
            tot_sales = df_inv['grand_total'].sum()
            paid_sales = df_inv[df_inv['payment_status']=='Paid']['grand_total'].sum()
            avg_ticket = df_inv['grand_total'].mean()
            inv_cnt = len(df_inv)
            
            c1.metric("Total Sales Volume", f"₹{tot_sales:,.2f}")
            c2.metric("Collected Revenue", f"₹{paid_sales:,.2f}")
            c3.metric("Average Invoice Value", f"₹{avg_ticket:,.2f}")
            c4.metric("Total Invoices", f"{inv_cnt}")
            st.divider()
            
            # Charts Row
            col_s1, col_s2 = st.columns(2)
            with col_s1:
                st.write("**Revenue Growth Trajectory**")
                sales_trend = df_inv.groupby(df_inv['invoice_date_dt'].dt.strftime('%Y-%m'))['grand_total'].sum().reset_index()
                sales_trend.columns = ['Month', 'Revenue']
                fig_trend = px.area(sales_trend, x='Month', y='Revenue', markers=True, color_discrete_sequence=['#10b981'])
                fig_trend.update_layout(**chart_theme, height=320)
                st.plotly_chart(fig_trend, use_container_width=True)
                
            with col_s2:
                st.write("**Payment Status Breakdown**")
                status_pay = df_inv.groupby('payment_status')['grand_total'].sum().reset_index()
                fig_pay = px.pie(status_pay, values='grand_total', names='payment_status', hole=0.5, color_discrete_sequence=['#10b981', '#ef4444', '#f59e0b', '#8b5cf6'])
                fig_pay.update_layout(**chart_theme, height=320)
                st.plotly_chart(fig_pay, use_container_width=True)
                
            st.divider()
            st.write("**Top Revenue Contributing Customers**")
            cust_sales = df_inv.groupby('customer_name')['grand_total'].sum().reset_index().sort_values('grand_total', ascending=False).head(10)
            fig_cust = px.bar(cust_sales, x='grand_total', y='customer_name', orientation='h', color='grand_total', color_continuous_scale='Greens')
            fig_cust.update_layout(**chart_theme, height=300, yaxis=dict(autorange="reversed"))
            st.plotly_chart(fig_cust, use_container_width=True)

            st.divider()
            st.dataframe(df_inv[['invoice_number', 'invoice_date', 'customer_name', 'subtotal', 'discount_amount', 'grand_total', 'payment_status']], use_container_width=True, hide_index=True)
            csv_sales = df_inv.to_csv(index=False).encode('utf-8')
            st.download_button("📥 Download Full Sales Report (CSV)", data=csv_sales, file_name="sales_report.csv", mime="text/csv")
        else:
            st.info("No sales data available for analytics.")

    # TAB 2: EXPENSE ANALYTICS
    with tabs[1]:
        st.subheader("💸 Expense & Cost Analytics")
        if not df_exp.empty:
            df_exp['expense_date_dt'] = pd.to_datetime(df_exp['expense_date'])
            tot_exp = df_exp['amount'].sum()
            avg_exp = df_exp['amount'].mean()
            cat_cnt = df_exp['category'].nunique()
            
            e1, e2, e3 = st.columns(3)
            e1.metric("Total Operational Expenses", f"₹{tot_exp:,.2f}")
            e2.metric("Average Expense Transaction", f"₹{avg_exp:,.2f}")
            e3.metric("Active Cost Categories", f"{cat_cnt}")
            st.divider()

            col_e1, col_e2 = st.columns(2)
            with col_e1:
                st.write("**Category Cost Distribution**")
                exp_cat = df_exp.groupby('category')['amount'].sum().reset_index().sort_values('amount', ascending=False)
                fig_exp_cat = px.bar(exp_cat, x='category', y='amount', color='category', color_discrete_sequence=px.colors.qualitative.Bold)
                fig_exp_cat.update_layout(**chart_theme, height=320, showlegend=False)
                st.plotly_chart(fig_exp_cat, use_container_width=True)
                
            with col_e2:
                st.write("**Payment Mode Split**")
                exp_mode = df_exp.groupby('payment_mode')['amount'].sum().reset_index()
                fig_exp_mode = px.pie(exp_mode, values='amount', names='payment_mode', hole=0.5, color_discrete_sequence=px.colors.qualitative.Pastel)
                fig_exp_mode.update_layout(**chart_theme, height=320)
                st.plotly_chart(fig_exp_mode, use_container_width=True)

            st.divider()
            st.dataframe(df_exp[['expense_id', 'expense_date', 'category', 'vendor_name', 'amount', 'payment_mode']], use_container_width=True, hide_index=True)
            csv_exp = df_exp.to_csv(index=False).encode('utf-8')
            st.download_button("📥 Download Expense Report (CSV)", data=csv_exp, file_name="expense_report.csv", mime="text/csv")
        else:
            st.info("No expense data available for analytics.")

    # TAB 3: EXECUTIVE P&L DASHBOARD
    with tabs[2]:
        st.subheader("⚖️ Executive Profit & Loss Dashboard")
        total_sales = df_inv['grand_total'].sum() if not df_inv.empty else 0.0
        total_costs = df_exp['amount'].sum() if not df_exp.empty else 0.0
        net_pl = total_sales - total_costs
        margin_pct = (net_pl / total_sales * 100) if total_sales > 0 else 0.0
        
        p1, p2, p3, p4 = st.columns(4)
        p1.metric("Gross Revenue", f"₹{total_sales:,.2f}")
        p2.metric("Total Expenses", f"₹{total_costs:,.2f}")
        p3.metric("Net Profit / Loss", f"₹{net_pl:,.2f}", delta=f"{margin_pct:.1f}% Margin")
        p4.metric("Profit Margin %", f"{margin_pct:.1f}%")
        st.divider()

        col_p1, col_p2 = st.columns(2)
        with col_p1:
            st.write("**Revenue vs Expenses Overview**")
            df_pl_summary = pd.DataFrame({
                'Financial Metric': ['Gross Revenue', 'Total Expenses', 'Net Profit'],
                'Amount': [total_sales, total_costs, net_pl]
            })
            fig_pl_bar = px.bar(df_pl_summary, x='Financial Metric', y='Amount', color='Financial Metric', 
                                color_discrete_map={'Gross Revenue': '#10b981', 'Total Expenses': '#ef4444', 'Net Profit': '#059669'})
            fig_pl_bar.update_layout(**chart_theme, height=330, showlegend=False)
            st.plotly_chart(fig_pl_bar, use_container_width=True)
            
        with col_p2:
            st.write("**Profitability Gauge Meter**")
            fig_gauge = go.Figure(go.Indicator(
                mode = "gauge+number",
                value = max(0, margin_pct),
                domain = {'x': [0, 1], 'y': [0, 1]},
                title = {'text': "Net Profit Margin %"},
                gauge = {
                    'axis': {'range': [None, 100]},
                    'bar': {'color': "#10b981"},
                    'steps' : [
                        {'range': [0, 20], 'color': "#fee2e2"},
                        {'range': [20, 50], 'color': "#fef3c7"},
                        {'range': [50, 100], 'color': "#dcfce7"}
                    ]
                }
            ))
            fig_gauge.update_layout(**chart_theme, height=330)
            st.plotly_chart(fig_gauge, use_container_width=True)

    # TAB 4: GST TAX FILING
    with tabs[3]:
        st.subheader("🏛️ GST Tax Liability Analytics (GSTR-1)")
        if not df_inv.empty:
            cgst_total = df_inv['cgst_amount'].sum() if 'cgst_amount' in df_inv.columns else 0.0
            sgst_total = df_inv['sgst_amount'].sum() if 'sgst_amount' in df_inv.columns else 0.0
            igst_total = df_inv['igst_amount'].sum() if 'igst_amount' in df_inv.columns else 0.0
            total_gst = cgst_total + sgst_total + igst_total
            
            g1, g2, g3, g4 = st.columns(4)
            g1.metric("Total CGST", f"₹{cgst_total:,.2f}")
            g2.metric("Total SGST", f"₹{sgst_total:,.2f}")
            g3.metric("Total IGST", f"₹{igst_total:,.2f}")
            g4.metric("Total GST Liability", f"₹{total_gst:,.2f}")
            st.divider()

            st.write("**GST Component Split**")
            df_gst_split = pd.DataFrame({
                'Tax Component': ['CGST', 'SGST', 'IGST'],
                'Collected Amount': [cgst_total, sgst_total, igst_total]
            })
            fig_gst = px.bar(df_gst_split, x='Tax Component', y='Collected Amount', color='Tax Component', color_discrete_sequence=['#3b82f6', '#8b5cf6', '#06b6d4'])
            fig_gst.update_layout(**chart_theme, height=300, showlegend=False)
            st.plotly_chart(fig_gst, use_container_width=True)

            st.divider()
            gst_df = df_inv[['invoice_number', 'customer_name', 'invoice_date', 'subtotal', 'cgst_amount', 'sgst_amount', 'igst_amount', 'grand_total']]
            st.dataframe(gst_df, use_container_width=True, hide_index=True)
            csv_gst = gst_df.to_csv(index=False).encode('utf-8')
            st.download_button("📥 Download GST Tax Report (CSV)", data=csv_gst, file_name="gst_report.csv", mime="text/csv")
        else:
            st.info("No sales data available for GST tax analysis.")

    # TAB 5: CUSTOMER INTELLIGENCE
    with tabs[4]:
        st.subheader("👥 Customer Directory & Ledger Analytics")
        if not df_cust.empty:
            tot_receivables = df_cust['outstanding_balance'].sum() if 'outstanding_balance' in df_cust.columns else 0.0
            active_cust_cnt = len(df_cust)
            due_cust_cnt = len(df_cust[df_cust['outstanding_balance'] > 0]) if 'outstanding_balance' in df_cust.columns else 0
            
            u1, u2, u3 = st.columns(3)
            u1.metric("Total Outstanding Receivables", f"₹{tot_receivables:,.2f}")
            u2.metric("Total Registered Clients", f"{active_cust_cnt}")
            u3.metric("Clients with Overdue Balance", f"{due_cust_cnt}")
            st.divider()

            if 'outstanding_balance' in df_cust.columns and tot_receivables > 0:
                st.write("**Top Overdue Client Receivables**")
                df_overdue = df_cust[df_cust['outstanding_balance'] > 0].sort_values('outstanding_balance', ascending=False).head(10)
                fig_due = px.bar(df_overdue, x='name', y='outstanding_balance', color='outstanding_balance', color_continuous_scale='Reds')
                fig_due.update_layout(**chart_theme, height=320)
                st.plotly_chart(fig_due, use_container_width=True)

            st.dataframe(df_cust[['customer_id', 'name', 'phone', 'gst_number', 'outstanding_balance']], use_container_width=True, hide_index=True)
        else:
            st.info("No customer records registered.")

    # TAB 6: PRODUCT ANALYTICS
    with tabs[5]:
        st.subheader("📦 Inventory & Product Performance Analytics")
        if not df_prod.empty:
            tot_prod_cnt = len(df_prod)
            low_stock_cnt = len(df_prod[df_prod['status'] == 'Low Stock']) if 'status' in df_prod.columns else 0
            out_stock_cnt = len(df_prod[df_prod['status'] == 'Out of Stock']) if 'status' in df_prod.columns else 0
            
            k1, k2, k3 = st.columns(3)
            k1.metric("Total Catalog Items", f"{tot_prod_cnt}")
            k2.metric("Low Stock Alerts", f"{low_stock_cnt}")
            k3.metric("Out of Stock Items", f"{out_stock_cnt}")
            st.divider()

            col_pr1, col_pr2 = st.columns(2)
            with col_pr1:
                st.write("**Stock Level Overview by Product**")
                fig_stock = px.bar(df_prod.head(10), x='name', y='stock', color='status', color_discrete_map={'In Stock': '#10b981', 'Low Stock': '#f59e0b', 'Out of Stock': '#ef4444'})
                fig_stock.update_layout(**chart_theme, height=320)
                st.plotly_chart(fig_stock, use_container_width=True)
                
            with col_pr2:
                st.write("**Selling Price vs Cost Price Analysis**")
                fig_price = px.bar(df_prod.head(10), x='name', y=['price', 'cost_price'], barmode='group', color_discrete_sequence=['#6366f1', '#94a3b8'])
                fig_price.update_layout(**chart_theme, height=320)
                st.plotly_chart(fig_price, use_container_width=True)

            st.dataframe(df_prod[['product_id', 'name', 'category', 'price', 'cost_price', 'stock', 'status']], use_container_width=True, hide_index=True)
        else:
            st.info("No product inventory data available.")
