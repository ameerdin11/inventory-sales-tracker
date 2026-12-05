from datetime import date, datetime, time, timezone

import pandas as pd
import streamlit as st

from services.api_client import APIError
from services.product_service import get_products
from services.stock_service import create_movement, get_movements


def _utc_iso(day: date, end_of_day: bool = False) -> str:
    clock = time.max if end_of_day else time.min
    return datetime.combine(day, clock, tzinfo=timezone.utc).isoformat()


def _movement_table(movements: list, products: list):
    frame = pd.DataFrame(movements)
    if frame.empty:
        return frame

    product_names = {
        item["id"]: f"{item['name']} — {item['sku']}"
        for item in products
    }
    frame["product"] = frame["product_id"].map(product_names)
    frame["created_at"] = pd.to_datetime(frame["created_at"], utc=True).dt.strftime(
        "%b %d, %Y %H:%M UTC"
    )
    frame = frame.rename(
        columns={
            "id": "ID",
            "product": "Product",
            "movement_type": "Type",
            "quantity": "Quantity",
            "stock_after": "Stock after",
            "note": "Reason",
            "created_at": "Date and time",
        }
    )
    return frame[
        ["ID", "Product", "Type", "Quantity", "Stock after", "Reason", "Date and time"]
    ]


def show_stock_movements(token: str):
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
        .st-key-stock-movements-page {
            max-width: 1320px;
            margin: 0 auto;
        }
        .stock-movements-page-header {
            margin: 0 0 22px;
        }
        .stock-movements-page-eyebrow {
            margin: 0 0 6px;
            color: #647d9e;
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.12em;
        }
        .stock-movements-page-header h1 {
            margin: 0;
            color: #172033;
            font-size: 2rem;
            font-weight: 700;
        }
        .stock-movements-page-subtitle {
            margin: 4px 0 0;
            color: #707b8b;
            font-size: 0.92rem;
        }
        .st-key-stock-movement-form-card,
        .st-key-stock-movement-history-card {
            margin-top: 18px;
            padding: 18px 20px;
            border: 1px solid #e4e9f1;
            border-radius: 14px;
            background: #fff;
            box-shadow: 0 5px 16px rgba(27, 45, 75, 0.06);
        }
        .stock-movements-card-title {
            margin: 0 0 14px;
            color: #172033;
            font-size: 1.08rem;
            font-weight: 700;
        }
        .st-key-stock-movement-form-card [data-testid="stForm"] {
            padding: 8px 0 0;
            border: 0;
            background: transparent;
        }
        .st-key-stock-movement-form-card [data-testid="stTextInput"] input,
        .st-key-stock-movement-form-card [data-testid="stNumberInput"] input,
        .st-key-stock-movement-form-card [data-testid="stSelectbox"] input,
        .st-key-stock-movement-history-card [data-testid="stSelectbox"] input {
            border: 1px solid #d8dee8;
            border-radius: 8px;
            background: #eef1f5;
            color: #202a39;
        }
        .st-key-stock-movement-form-card [data-testid="stFormSubmitButton"] button {
            min-height: 38px;
            border: 0;
            border-radius: 8px;
            background: #f15c50;
            color: #fff;
            font-weight: 600;
        }
        .st-key-stock-movement-form-card [data-testid="stFormSubmitButton"] button:hover {
            background: #df4d43;
            color: #fff;
        }
        .st-key-stock-movement-history-card [data-testid="stDataFrame"] {
            border: 0;
        }
        @media (max-width: 760px) {
            [data-testid="stMainBlockContainer"] {
                padding: 1.3rem 1rem 2rem;
            }
            .st-key-stock-movement-form-card,
            .st-key-stock-movement-history-card {
                padding: 14px 12px;
            }
            .st-key-stock-movement-form-card [data-testid="stForm"] [data-testid="stHorizontalBlock"],
            .st-key-stock-movement-history-card [data-testid="stHorizontalBlock"] {
                flex-direction: column;
            }
            .st-key-stock-movement-form-card [data-testid="stForm"] [data-testid="stColumn"],
            .st-key-stock-movement-history-card [data-testid="stColumn"] {
                min-width: 100% !important;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    with st.container(key="stock-movements-page"):
        st.markdown(
            """
            <div class="stock-movements-page-header">
              <p class="stock-movements-page-eyebrow">INVENTORY MANAGEMENT</p>
              <h1>Stock Movements</h1>
              <p class="stock-movements-page-subtitle">Record stock changes and review your inventory history.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        try:
            products = get_products(token)
        except APIError as error:
            st.error(error.detail)
            return

        if not products:
            st.info("Add products before recording stock movements.")
            return

        with st.container(key="stock-movement-form-card"):
            st.markdown(
                '<h2 class="stock-movements-card-title">Record a movement</h2>',
                unsafe_allow_html=True,
            )
            st.caption("Stock In adds units, Stock Out removes units, and Adjust applies a signed change.")
            with st.form("create_movement_form"):
                product_column, type_column = st.columns([1.5, 1])
                with product_column:
                    selected_product = st.selectbox(
                        "Product",
                        products,
                        format_func=lambda item: (
                            f"{item['name']} — {item['sku']} (stock: {item['quantity']})"
                        ),
                    )
                with type_column:
                    movement_type = st.selectbox("Movement type", ["IN", "OUT", "ADJUST"])

                quantity_column, reason_column = st.columns([1, 1.5])
                with quantity_column:
                    if movement_type == "ADJUST":
                        quantity = st.number_input(
                            "Adjustment quantity (+ or -)",
                            min_value=-1_000_000,
                            max_value=1_000_000,
                            step=1,
                            value=1,
                        )
                        st.caption("Use a negative amount to reduce stock.")
                    else:
                        quantity = st.number_input("Quantity", min_value=1, step=1, value=1)
                with reason_column:
                    note = st.text_input("Reason (required)", max_chars=255)

                st.caption(
                    f"Current stock for {selected_product['name']}: "
                    f"{selected_product['quantity']} units."
                )
                submitted = st.form_submit_button("Record movement")

            if submitted:
                if not note.strip():
                    st.error("Reason is required.")
                else:
                    try:
                        create_movement(
                            {
                                "product_id": selected_product["id"],
                                "movement_type": movement_type,
                                "quantity": int(quantity),
                                "note": note.strip(),
                            },
                            token,
                        )
                    except APIError as error:
                        st.error(error.detail)
                    else:
                        st.success("Stock movement recorded.")
                        st.rerun()

        with st.container(key="stock-movement-history-card"):
            st.markdown(
                '<h2 class="stock-movements-card-title">Movement history</h2>',
                unsafe_allow_html=True,
            )
            product_column, type_column, date_column = st.columns([1.3, 0.8, 0.8])
            with product_column:
                product_filter = st.selectbox(
                    "Filter by product",
                    [None] + products,
                    format_func=lambda item: (
                        "All products"
                        if item is None
                        else f"{item['name']} — {item['sku']}"
                    ),
                    key="movement_product_filter",
                )
            with type_column:
                type_filter = st.selectbox(
                    "Filter by type",
                    ["All", "IN", "OUT", "ADJUST"],
                    key="movement_type_filter",
                )
            with date_column:
                use_dates = st.checkbox("Filter by date", key="movement_use_dates")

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
                movements = get_movements(
                    token,
                    product_id=product_filter["id"] if product_filter else None,
                    movement_type=None if type_filter == "All" else type_filter,
                    start_date=start_date,
                    end_date=end_date,
                )
            except APIError as error:
                st.error(error.detail)
                return

            if movements:
                st.dataframe(
                    _movement_table(movements, products),
                    width="stretch",
                    hide_index=True,
                    column_config={
                        "ID": st.column_config.NumberColumn("ID", format="%d"),
                        "Product": st.column_config.TextColumn("Product"),
                        "Type": st.column_config.TextColumn("Type"),
                        "Quantity": st.column_config.NumberColumn("Quantity", format="%d"),
                        "Stock after": st.column_config.NumberColumn("Stock after", format="%d"),
                        "Reason": st.column_config.TextColumn("Reason"),
                        "Date and time": st.column_config.TextColumn("Date and time"),
                    },
                )
            else:
                st.info("No stock movements match these filters.")