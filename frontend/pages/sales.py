from datetime import date, datetime, time, timezone

import pandas as pd
import streamlit as st

from services.api_client import APIError
from services.product_service import get_products
from services.sales_service import create_sale, get_sales


def _utc_iso(day: date, end_of_day: bool = False) -> str:
    clock = time.max if end_of_day else time.min
    return datetime.combine(day, clock, tzinfo=timezone.utc).isoformat()


def _sales_table(sales: list, products: list):
    frame = pd.DataFrame(sales)
    if frame.empty:
        return frame

    product_names = {
        item["id"]: f"{item['name']} — {item['sku']}"
        for item in products
    }
    frame["product"] = frame["product_id"].map(product_names)
    for column in ("unit_price", "unit_cost", "total_amount"):
        frame[column] = pd.to_numeric(frame[column])
    frame["created_at"] = pd.to_datetime(frame["created_at"], utc=True).dt.strftime(
        "%b %d, %Y %H:%M UTC"
    )
    frame = frame.rename(
        columns={
            "id": "ID",
            "product": "Product",
            "quantity": "Quantity",
            "unit_price": "Unit price",
            "unit_cost": "Unit cost",
            "total_amount": "Total amount",
            "created_at": "Date and time",
        }
    )
    return frame[
        [
            "ID",
            "Product",
            "Quantity",
            "Unit price",
            "Unit cost",
            "Total amount",
            "Date and time",
        ]
    ]


def show_sales(token: str):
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
        .st-key-sales-page {
            max-width: 1320px;
            margin: 0 auto;
        }
        .sales-page-header {
            margin: 0 0 22px;
        }
        .sales-page-eyebrow {
            margin: 0 0 6px;
            color: #647d9e;
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.12em;
        }
        .sales-page-header h1 {
            margin: 0;
            color: #172033;
            font-size: 2rem;
            font-weight: 700;
        }
        .sales-page-subtitle {
            margin: 4px 0 0;
            color: #707b8b;
            font-size: 0.92rem;
        }
        .st-key-sales-form-card,
        .st-key-sales-history-card {
            margin-top: 18px;
            padding: 18px 20px;
            border: 1px solid #e4e9f1;
            border-radius: 14px;
            background: #fff;
            box-shadow: 0 5px 16px rgba(27, 45, 75, 0.06);
        }
        .sales-card-title {
            margin: 0 0 14px;
            color: #172033;
            font-size: 1.08rem;
            font-weight: 700;
        }
        .st-key-sales-form-card [data-testid="stForm"] {
            padding: 8px 0 0;
            border: 0;
            background: transparent;
        }
        .st-key-sales-form-card [data-testid="stNumberInput"] input,
        .st-key-sales-form-card [data-testid="stSelectbox"] input,
        .st-key-sales-history-card [data-testid="stSelectbox"] input {
            border: 1px solid #d8dee8;
            border-radius: 8px;
            background: #eef1f5;
            color: #202a39;
        }
        .st-key-sales-form-card [data-testid="stFormSubmitButton"] button {
            min-height: 38px;
            border: 0;
            border-radius: 8px;
            background: #f15c50;
            color: #fff;
            font-weight: 600;
        }
        .st-key-sales-form-card [data-testid="stFormSubmitButton"] button:hover {
            background: #df4d43;
            color: #fff;
        }
        .st-key-sales-history-card [data-testid="stDataFrame"] {
            border: 0;
        }
        @media (max-width: 760px) {
            [data-testid="stMainBlockContainer"] {
                padding: 1.3rem 1rem 2rem;
            }
            .st-key-sales-form-card,
            .st-key-sales-history-card {
                padding: 14px 12px;
            }
            .st-key-sales-form-card [data-testid="stForm"] [data-testid="stHorizontalBlock"],
            .st-key-sales-history-card [data-testid="stHorizontalBlock"] {
                flex-direction: column;
            }
            .st-key-sales-form-card [data-testid="stForm"] [data-testid="stColumn"],
            .st-key-sales-history-card [data-testid="stColumn"] {
                min-width: 100% !important;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    with st.container(key="sales-page"):
        st.markdown(
            """
            <div class="sales-page-header">
              <p class="sales-page-eyebrow">INVENTORY MANAGEMENT</p>
              <h1>Sales</h1>
              <p class="sales-page-subtitle">Record transactions and review completed sales.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        try:
            products = get_products(token)
        except APIError as error:
            st.error(error.detail)
            return

        if products:
            with st.container(key="sales-form-card"):
                st.markdown(
                    '<h2 class="sales-card-title">Record a sale</h2>',
                    unsafe_allow_html=True,
                )
                with st.form("create_sale_form"):
                    product_column, quantity_column = st.columns([1.5, 0.7])
                    with product_column:
                        selected = st.selectbox(
                            "Product",
                            products,
                            format_func=lambda item: (
                                f"{item['name']} — {item['sku']} "
                                f"(stock: {item['quantity']})"
                            ),
                        )
                    with quantity_column:
                        quantity = st.number_input(
                            "Quantity",
                            min_value=1,
                            step=1,
                            value=1,
                        )
                    st.caption(
                        f"Available stock for {selected['name']}: "
                        f"{selected['quantity']} units."
                    )
                    submitted = st.form_submit_button("Record sale")
                if submitted:
                    try:
                        create_sale(
                            {"product_id": selected["id"], "quantity": int(quantity)},
                            token,
                        )
                    except APIError as error:
                        st.error(error.detail)
                    else:
                        st.success("Sale recorded and stock updated.")
                        st.rerun()
        else:
            st.info("Add products before recording sales.")

        with st.container(key="sales-history-card"):
            st.markdown(
                '<h2 class="sales-card-title">Sales history</h2>',
                unsafe_allow_html=True,
            )
            product_column, date_column = st.columns([1.3, 0.8])
            with product_column:
                product_filter = st.selectbox(
                    "Filter by product",
                    [None] + products,
                    format_func=lambda item: (
                        "All products"
                        if item is None
                        else f"{item['name']} — {item['sku']}"
                    ),
                    key="sales_product_filter",
                )
            with date_column:
                use_dates = st.checkbox("Filter sales by date", key="sales_use_dates")

            start_date = end_date = None
            if use_dates:
                start_col, end_col = st.columns(2)
                with start_col:
                    start_value = st.date_input("From")
                with end_col:
                    end_value = st.date_input("To")
                if start_value > end_value:
                    st.error("The start date must be on or before the end date.")
                    return
                start_date = _utc_iso(start_value)
                end_date = _utc_iso(end_value, end_of_day=True)

            try:
                sales = get_sales(
                    token,
                    product_id=product_filter["id"] if product_filter else None,
                    start_date=start_date,
                    end_date=end_date,
                )
            except APIError as error:
                st.error(error.detail)
                return

            if sales:
                st.dataframe(
                    _sales_table(sales, products),
                    width="stretch",
                    hide_index=True,
                    column_config={
                        "ID": st.column_config.NumberColumn("ID", format="%d"),
                        "Product": st.column_config.TextColumn("Product"),
                        "Quantity": st.column_config.NumberColumn("Quantity", format="%d"),
                        "Unit price": st.column_config.NumberColumn("Unit price", format="$%.2f"),
                        "Unit cost": st.column_config.NumberColumn("Unit cost", format="$%.2f"),
                        "Total amount": st.column_config.NumberColumn(
                            "Total amount",
                            format="$%.2f",
                        ),
                        "Date and time": st.column_config.TextColumn("Date and time"),
                    },
                )
            else:
                st.info("No sales match these filters.")