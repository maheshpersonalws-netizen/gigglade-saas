import streamlit as st
import pandas as pd
import database as db
import os

def render_product_module():
    st.title("📦 Product & Inventory Catalog")
    st.caption("Manage items, pricing, stock levels, HSN codes, and inventory status alerts")
    
    tabs = st.tabs(["📋 Inventory Catalog", "➕ Add Product", "✏️ Edit Product", "🗑️ Delete Product"])
    products = db.get_all_products()

    # TAB 1: INVENTORY CATALOG
    with tabs[0]:
        st.subheader("Inventory Stock List")
        c_search, c_filter = st.columns([3, 1])
        with c_search:
            search_term = st.text_input("🔍 Search by Name, SKU, HSN Code, or Category:", key="prod_search_input")
        with c_filter:
            status_filter = st.selectbox("Status Filter", ["All Statuses", "In Stock", "Low Stock", "Out of Stock"])
            
        filtered_products = products
        if search_term.strip():
            st_lower = search_term.strip().lower()
            filtered_products = [
                p for p in filtered_products
                if st_lower in p['name'].lower() or st_lower in p['product_id'].lower()
                or st_lower in p.get('sku','').lower() or st_lower in p.get('category','').lower()
            ]
            
        if status_filter != "All Statuses":
            filtered_products = [p for p in filtered_products if p.get('status') == status_filter]

        if filtered_products:
            df_prod = pd.DataFrame(filtered_products)
            display_df = df_prod[['product_id', 'name', 'category', 'sku', 'price', 'cost_price', 'stock', 'status', 'gst_pct']]
            display_df.columns = ['ID', 'Product Name', 'Category', 'SKU', 'Price (₹)', 'Cost (₹)', 'Stock', 'Status', 'GST %']
            st.dataframe(display_df, use_container_width=True, hide_index=True)
            
            st.divider()
            st.subheader("🖼️ Product Cards View")
            cols = st.columns(3)
            for idx, prod in enumerate(filtered_products):
                with cols[idx % 3]:
                    status = prod.get('status', 'In Stock')
                    status_color = "#10b981" if status == "In Stock" else ("#f59e0b" if status == "Low Stock" else "#ef4444")
                    img_path = prod.get('image_path', '')
                    
                    st.markdown(f"""
                    <div class="fintech-card" style="margin-bottom: 1rem;">
                        <div class="card-name">{prod['name']}</div>
                        <div class="card-sub">Category: {prod.get('category','General')} | SKU: {prod.get('sku','N/A')}</div>
                        <div class="card-detail">HSN: {prod.get('hsn_code','N/A')} | GST: {prod.get('gst_pct',18)}%</div>
                        <div style="font-size: 1.25rem; font-weight: 800; color: #38bdf8; margin: 0.4rem 0;">₹{prod.get('price',0.0):,.2f} / {prod.get('unit','Pcs')}</div>
                        <div class="card-sub">Cost Price: ₹{prod.get('cost_price',0.0):,.2f}</div>
                        <hr style="margin: 0.6rem 0; border: 0; border-top: 1px solid rgba(255,255,255,0.1);">
                        <div style="display: flex; justify-content: space-between; align-items: center;">
                            <span class="card-detail" style="font-weight: 700;">Stock: {prod.get('stock',0)} {prod.get('unit','Pcs')}</span>
                            <span style="background-color: {status_color}; color: white; padding: 3px 10px; border-radius: 12px; font-size: 0.75rem; font-weight: 700;">{status}</span>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    if img_path and os.path.exists(img_path):
                        st.image(img_path, use_container_width=True)
        else:
            st.info("No products found matching your criteria.")

    # TAB 2: ADD PRODUCT
    with tabs[1]:
        st.subheader("➕ Add New Product to Inventory")
        next_id = f"PROD-{len(products) + 1:04d}"
        
        with st.form("add_product_form"):
            col1, col2 = st.columns(2)
            with col1:
                product_id = st.text_input("Product ID *", value=next_id)
                name = st.text_input("Product Name *")
                category = st.text_input("Category", value="General")
                sku = st.text_input("SKU Code")
                barcode = st.text_input("Barcode Number")
            
            with col2:
                hsn_code = st.text_input("HSN Code")
                unit = st.selectbox("Unit of Measurement", ["Pcs", "Kg", "Ltr", "Box", "Mtr", "Set", "Pack", "Pair"])
                gst_pct = st.selectbox("GST Rate (%)", [0.0, 5.0, 12.0, 18.0, 28.0], index=3)
                description = st.text_area("Product Description", height=68)
                
            col3, col4, col5, col6 = st.columns(4)
            with col3:
                price = st.number_input("Selling Price (₹) *", min_value=0.0, step=10.0)
            with col4:
                cost_price = st.number_input("Cost Price (₹)", min_value=0.0, step=10.0)
            with col5:
                stock = st.number_input("Current Stock", min_value=0, step=1)
            with col6:
                min_stock = st.number_input("Minimum Stock Alert Level", min_value=0, value=5, step=1)

            prod_img = st.file_uploader("Upload Product Image", type=['jpg', 'jpeg', 'png'], key="add_prod_img")
            submit_btn = st.form_submit_button("💾 Save Product", type="primary", use_container_width=True)

            if submit_btn:
                if not name.strip():
                    st.error("Product Name is required.")
                elif price <= 0:
                    st.error("Selling Price must be greater than 0.")
                else:
                    image_path = ""
                    if prod_img is not None:
                        img_filename = f"prod_{product_id.strip()}_{prod_img.name}"
                        full_img_path = os.path.join(db.PRODUCTS_DIR, img_filename)
                        with open(full_img_path, "wb") as f:
                            f.write(prod_img.getbuffer())
                        image_path = full_img_path

                    prod_data = {
                        'product_id': product_id.strip(),
                        'name': name.strip(),
                        'category': category.strip(),
                        'description': description.strip(),
                        'price': price,
                        'cost_price': cost_price,
                        'stock': int(stock),
                        'min_stock': int(min_stock),
                        'sku': sku.strip(),
                        'barcode': barcode.strip(),
                        'hsn_code': hsn_code.strip(),
                        'gst_pct': gst_pct,
                        'unit': unit,
                        'image_path': image_path
                    }
                    try:
                        db.add_product(prod_data)
                        st.success(f"✅ Product '{name}' successfully added!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error adding product: {str(e)}")

    # TAB 3: EDIT PRODUCT
    with tabs[2]:
        st.subheader("✏️ Edit Product Details & Stock")
        if products:
            prod_dict = {f"{p['name']} ({p['product_id']})": p for p in products}
            selected_prod_name = st.selectbox("Select Product to Edit:", list(prod_dict.keys()))
            selected_prod = prod_dict[selected_prod_name]

            with st.form("edit_product_form"):
                col1, col2 = st.columns(2)
                with col1:
                    name = st.text_input("Product Name *", value=selected_prod['name'])
                    category = st.text_input("Category", value=selected_prod.get('category','General'))
                    sku = st.text_input("SKU Code", value=selected_prod.get('sku',''))
                    barcode = st.text_input("Barcode Number", value=selected_prod.get('barcode',''))
                
                with col2:
                    hsn_code = st.text_input("HSN Code", value=selected_prod.get('hsn_code',''))
                    unit_list = ["Pcs", "Kg", "Ltr", "Box", "Mtr", "Set", "Pack", "Pair"]
                    unit_idx = unit_list.index(selected_prod.get('unit','Pcs')) if selected_prod.get('unit','Pcs') in unit_list else 0
                    unit = st.selectbox("Unit of Measurement", unit_list, index=unit_idx)
                    gst_list = [0.0, 5.0, 12.0, 18.0, 28.0]
                    gst_idx = gst_list.index(selected_prod.get('gst_pct', 18.0)) if selected_prod.get('gst_pct', 18.0) in gst_list else 3
                    gst_pct = st.selectbox("GST Rate (%)", gst_list, index=gst_idx)
                    description = st.text_area("Product Description", value=selected_prod.get('description',''), height=68)
                    
                col3, col4, col5, col6 = st.columns(4)
                with col3:
                    price = st.number_input("Selling Price (₹) *", value=float(selected_prod.get('price',0.0)), min_value=0.0, step=10.0)
                with col4:
                    cost_price = st.number_input("Cost Price (₹)", value=float(selected_prod.get('cost_price',0.0)), min_value=0.0, step=10.0)
                with col5:
                    stock = st.number_input("Current Stock", value=int(selected_prod.get('stock',0)), min_value=0, step=1)
                with col6:
                    min_stock = st.number_input("Minimum Stock Alert Level", value=int(selected_prod.get('min_stock',5)), min_value=0, step=1)

                existing_img = selected_prod.get('image_path','')
                if existing_img and os.path.exists(existing_img):
                    st.image(existing_img, width=100)
                edit_prod_img = st.file_uploader("Upload New Image to Replace", type=['jpg', 'jpeg', 'png'], key="edit_prod_img")

                update_btn = st.form_submit_button("💾 Update Product Details", type="primary", use_container_width=True)

                if update_btn:
                    if not name.strip():
                        st.error("Product Name is required.")
                    else:
                        image_path = existing_img
                        if edit_prod_img is not None:
                            img_filename = f"prod_{selected_prod['product_id']}_{edit_prod_img.name}"
                            full_img_path = os.path.join(db.PRODUCTS_DIR, img_filename)
                            with open(full_img_path, "wb") as f:
                                f.write(edit_prod_img.getbuffer())
                            image_path = full_img_path

                        prod_data = {
                            'name': name.strip(),
                            'category': category.strip(),
                            'description': description.strip(),
                            'price': price,
                            'cost_price': cost_price,
                            'stock': int(stock),
                            'min_stock': int(min_stock),
                            'sku': sku.strip(),
                            'barcode': barcode.strip(),
                            'hsn_code': hsn_code.strip(),
                            'gst_pct': gst_pct,
                            'unit': unit,
                            'image_path': image_path
                        }
                        try:
                            db.update_product(selected_prod['id'], prod_data)
                            st.success("✅ Product updated successfully!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error updating product: {str(e)}")
        else:
            st.info("No products available to edit.")

    # TAB 4: DELETE PRODUCT
    with tabs[3]:
        st.subheader("🗑️ Delete Product")
        if products:
            prod_dict = {f"{p['name']} ({p['product_id']})": p for p in products}
            del_prod_name = st.selectbox("Select Product to Remove:", list(prod_dict.keys()), key="del_prod_select")
            del_prod = prod_dict[del_prod_name]
            
            st.warning(f"⚠️ Are you sure you want to remove '{del_prod['name']}' from catalog?")
            if st.button("🔴 Confirm Delete Product", type="primary"):
                try:
                    db.delete_product(del_prod['id'])
                    st.success("Product successfully removed.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Failed to delete product: {str(e)}")
        else:
            st.info("No products available to delete.")
