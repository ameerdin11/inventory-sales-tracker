import pandas as pd
import streamlit as st

from services.api_client import APIError
from services.category_service import get_categories
from services.product_service import (
    create_product,
    delete_product,
    get_low_stock_products,
    get_products,
    update_product,
)
from services.supplier_service import get_suppliers


def _product_form_fields(categories: list, suppliers: list, key_prefix: str, product=None):
    category_ids = [item["id"] for item in categories]
    supplier_ids = [item["id"] for item in suppliers]
    category_default = product["category_id"] if product else categories[0]["id"]
    supplier_default = product["supplier_id"] if product else suppliers[0]["id"]
    category_index = list(category_ids).index(category_default) if category_default in category_ids else 0
    supplier_index = list(supplier_ids).index(supplier_default) if supplier_default in supplier_ids else 0

    name_column, sku_column = st.columns(2)
    with name_column:
        name = st.text_input(
            "Product name",
            value=product["name"] if product else "",
            key=f"{key_prefix}_name",
        )
    with sku_column:
        sku = st.text_input(
            "SKU",
            value=product["sku"] if product else "",
            key=f"{key_prefix}_sku",
        )

    selling_column, cost_column, reorder_column = st.columns(3)
    with selling_column:
        selling_price = st.number_input(
            "Selling price",
            min_value=0.0,
            value=float(product["selling_price"]) if product else 0.0,
            step=0.01,
            format="%.2f",
            key=f"{key_prefix}_selling",
        )
    with cost_column:
        cost_price = st.number_input(
            "Cost price",
            min_value=0.0,
            value=float(product["cost_price"]) if product else 0.0,
            step=0.01,
            format="%.2f",
            key=f"{key_prefix}_cost",
        )
    with reorder_column:
        reorder_level = st.number_input(
            "Reorder level",
            min_value=0,
            value=product["reorder_level"] if product else 0,
            step=1,
            key=f"{key_prefix}_reorder",
        )

    category_column, supplier_column = st.columns(2)
    with category_column:
        category = st.selectbox(
            "Category",
            categories,
            index=category_index,
            format_func=lambda item: item["name"],
            key=f"{key_prefix}_category",
        )
    with supplier_column:
        supplier = st.selectbox(
            "Supplier",
            suppliers,
            index=supplier_index,
            format_func=lambda item: item["name"],
            key=f"{key_prefix}_supplier",
        )
    return {
        "name": name.strip(),
        "sku": sku.strip(),
        "selling_price": selling_price,
        "cost_price": cost_price,
        "reorder_level": int(reorder_level),
        "category_id": category["id"],
        "supplier_id": supplier["id"],
    }


def _product_table(products: list, categories: list, suppliers: list):
    frame = pd.DataFrame(products)
    if frame.empty:
        return frame

    category_names = {item["id"]: item["name"] for item in categories}
    supplier_names = {item["id"]: item["name"] for item in suppliers}
    frame["category"] = frame["category_id"].map(category_names)
    frame["supplier"] = frame["supplier_id"].map(supplier_names)
    frame["selling_price"] = pd.to_numeric(frame["selling_price"])
    frame["cost_price"] = pd.to_numeric(frame["cost_price"])
    frame = frame.rename(
        columns={
            "id": "ID",
            "name": "Product",
            "sku": "SKU",
            "selling_price": "Selling price",
            "cost_price": "Cost price",
            "quantity": "Stock",
            "reorder_level": "Reorder level",
            "category": "Category",
            "supplier": "Supplier",
        }
    )
    return frame[
        [
            "ID",
            "Product",
            "SKU",
            "Selling price",
            "Cost price",
            "Stock",
            "Reorder level",
            "Category",
            "Supplier",
        ]
    ]


def show_products(token: str):
    st.markdown(
        """
        <style>
        [data-testid="stAppViewContainer"] {
            background: #f4f6fa;
        }
        [data-testid="stMainBlockContainer"] {
            max-width: 1420px;
            padding-top: 2rem;
            padding-bottom: 3rem;
        }
        .st-key-products-page {
            max-width: 1320px;
            margin: 0 auto;
        }
        .products-page-header {
            margin: 0 0 22px;
        }
        .products-page-eyebrow {
            margin: 0 0 6px;
            color: #647d9e;
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.12em;
        }
        .products-page-header h1 {
            margin: 0;
            color: #172033;
            font-size: 2rem;
            font-weight: 700;
        }
        .products-page-subtitle {
            margin: 4px 0 0;
            color: #707b8b;
            font-size: 0.92rem;
        }
        .st-key-products-filter-card,
        .st-key-products-catalog-card,
        .st-key-products-low-stock-card,
        .st-key-products-form-card {
            margin-top: 18px;
            padding: 18px 20px;
            border: 1px solid #e4e9f1;
            border-radius: 14px;
            background: #fff;
            box-shadow: 0 5px 16px rgba(27, 45, 75, 0.06);
        }
        .st-key-products-filter-card {
            margin-top: 0;
            padding: 12px 16px 2px;
        }
        .products-card-title {
            margin: 0 0 14px;
            color: #172033;
            font-size: 1.08rem;
            font-weight: 700;
        }
        .st-key-products-catalog-card [data-testid="stDataFrame"],
        .st-key-products-low-stock-card [data-testid="stDataFrame"] {
            border: 0;
        }
        .st-key-products-filter-card [data-testid="stTextInput"] input,
        .st-key-products-filter-card [data-testid="stSelectbox"] input,
        .st-key-products-form-card [data-testid="stTextInput"] input,
        .st-key-products-form-card [data-testid="stNumberInput"] input,
        .st-key-products-form-card [data-testid="stSelectbox"] input {
            border: 1px solid #d8dee8;
            border-radius: 8px;
            background: #eef1f5;
            color: #202a39;
        }
        .st-key-products-form-card [data-testid="stTabs"] button[role="tab"] {
            color: #6d7786;
            font-size: 0.86rem;
        }
        .st-key-products-form-card [data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
            color: #d65b54;
        }
        .st-key-products-form-card [data-testid="stTabHighlight"] {
            background: #e26057;
        }
        .st-key-products-form-card [data-testid="stForm"] {
            padding: 8px 0 0;
            border: 0;
            background: transparent;
        }
        .st-key-products-form-card [data-testid="stFormSubmitButton"] button {
            min-height: 38px;
            border: 0;
            border-radius: 8px;
            background: #f15c50;
            color: #fff;
            font-weight: 600;
        }
        .st-key-products-form-card [data-testid="stFormSubmitButton"] button:hover {
            background: #df4d43;
            color: #fff;
        }
        .st-key-products-form-card [data-testid="stButton"] button {
            border-radius: 8px;
        }
        @media (max-width: 760px) {
            [data-testid="stMainBlockContainer"] {
                padding: 1.3rem 1rem 2rem;
            }
            .st-key-products-filter-card,
            .st-key-products-catalog-card,
            .st-key-products-low-stock-card,
            .st-key-products-form-card {
                padding: 14px 12px;
            }
            .st-key-products-filter-card [data-testid="stHorizontalBlock"],
            .st-key-products-form-card [data-testid="stForm"] [data-testid="stHorizontalBlock"] {
                flex-direction: column;
            }
            .st-key-products-filter-card [data-testid="stColumn"],
            .st-key-products-form-card [data-testid="stForm"] [data-testid="stColumn"] {
                min-width: 100% !important;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    with st.container(key="products-page"):
        st.markdown(
            """
            <div class="products-page-header">
              <p class="products-page-eyebrow">INVENTORY MANAGEMENT</p>
              <h1>Products</h1>
              <p class="products-page-subtitle">Track your catalog, stock levels, and product details.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        try:
            categories = get_categories(token)
            suppliers = get_suppliers(token)
        except APIError as error:
            st.error(error.detail)
            return

        with st.container(key="products-filter-card"):
            search_column, category_column, supplier_column = st.columns([1.3, 1, 1])
            with search_column:
                search = st.text_input(
                    "Search",
                    placeholder="Search by product name or SKU",
                    label_visibility="collapsed",
                    key="products_search",
                )
            with category_column:
                category_filter = st.selectbox(
                    "Category",
                    [None] + categories,
                    format_func=lambda item: "All categories" if item is None else item["name"],
                    label_visibility="collapsed",
                    key="products_category_filter",
                )
            with supplier_column:
                supplier_filter = st.selectbox(
                    "Supplier",
                    [None] + suppliers,
                    format_func=lambda item: "All suppliers" if item is None else item["name"],
                    label_visibility="collapsed",
                    key="products_supplier_filter",
                )

        try:
            products = get_products(
                token,
                search=search.strip() or None,
                category_id=category_filter["id"] if category_filter else None,
                supplier_id=supplier_filter["id"] if supplier_filter else None,
            )
            low_stock = get_low_stock_products(token)
        except APIError as error:
            st.error(error.detail)
            return

        with st.container(key="products-catalog-card"):
            st.markdown('<h2 class="products-card-title">Product catalog</h2>', unsafe_allow_html=True)
            if products:
                st.dataframe(
                    _product_table(products, categories, suppliers),
                    width="stretch",
                    hide_index=True,
                    column_config={
                        "ID": st.column_config.NumberColumn("ID", format="%d"),
                        "Product": st.column_config.TextColumn("Product"),
                        "SKU": st.column_config.TextColumn("SKU"),
                        "Selling price": st.column_config.NumberColumn("Selling price", format="$%.2f"),
                        "Cost price": st.column_config.NumberColumn("Cost price", format="$%.2f"),
                        "Stock": st.column_config.NumberColumn("Stock", format="%d"),
                        "Reorder level": st.column_config.NumberColumn("Reorder level", format="%d"),
                        "Category": st.column_config.TextColumn("Category"),
                        "Supplier": st.column_config.TextColumn("Supplier"),
                    },
                )
            else:
                st.info("No products match these filters.")

        with st.container(key="products-low-stock-card"):
            st.markdown('<h2 class="products-card-title">Low-stock products</h2>', unsafe_allow_html=True)
            if low_stock:
                st.dataframe(
                    _product_table(low_stock, categories, suppliers),
                    width="stretch",
                    hide_index=True,
                    column_config={
                        "ID": st.column_config.NumberColumn("ID", format="%d"),
                        "Product": st.column_config.TextColumn("Product"),
                        "SKU": st.column_config.TextColumn("SKU"),
                        "Selling price": st.column_config.NumberColumn("Selling price", format="$%.2f"),
                        "Cost price": st.column_config.NumberColumn("Cost price", format="$%.2f"),
                        "Stock": st.column_config.NumberColumn("Stock", format="%d"),
                        "Reorder level": st.column_config.NumberColumn("Reorder level", format="%d"),
                        "Category": st.column_config.TextColumn("Category"),
                        "Supplier": st.column_config.TextColumn("Supplier"),
                    },
                )
            else:
                st.success("No products are currently at or below their reorder level.")

        with st.container(key="products-form-card"):
            add_tab, manage_tab = st.tabs(["Add product", "Edit or delete"])
            with add_tab:
                if not categories or not suppliers:
                    st.info("Create at least one category and one supplier before adding products.")
                else:
                    with st.form("create_product_form"):
                        product_data = _product_form_fields(categories, suppliers, "new_product")
                        st.caption("New products start with zero stock. Add inventory in Stock Movements.")
                        submitted = st.form_submit_button("Add product")
                    if submitted:
                        try:
                            create_product(product_data, token)
                        except APIError as error:
                            st.error(error.detail)
                        else:
                            st.success("Product added.")
                            st.rerun()

            with manage_tab:
                if not products:
                    st.info("There are no products in the current filtered list to manage.")
                    return
                selected = st.selectbox(
                    "Choose a product",
                    products,
                    format_func=lambda item: f"{item['name']} — {item['sku']}",
                    key="product_to_manage",
                )
                if not categories or not suppliers:
                    st.error("A category and supplier are required to edit this product.")
                    return
                with st.form("update_product_form"):
                    product_data = _product_form_fields(
                        categories,
                        suppliers,
                        f"edit_product_{selected['id']}",
                        product=selected,
                    )
                    st.caption(f"Current stock: {selected['quantity']} (changed only through Stock Movements or Sales).")
                    submitted = st.form_submit_button("Save changes")
                if submitted:
                    try:
                        update_product(selected["id"], product_data, token)
                    except APIError as error:
                        st.error(error.detail)
                    else:
                        st.success("Product updated.")
                        st.rerun()

                if st.button("Delete product", type="secondary"):
                    try:
                        delete_product(selected["id"], token)
                    except APIError as error:
                        st.error(error.detail)
                    else:
                        st.success("Product deleted.")
                        st.rerun()