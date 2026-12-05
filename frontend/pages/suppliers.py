import pandas as pd
import streamlit as st

from services.api_client import APIError
from services.supplier_service import (
    create_supplier,
    delete_supplier,
    get_suppliers,
    update_supplier,
)


def show_suppliers(token: str):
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
        .st-key-suppliers-page {
            max-width: 1320px;
            margin: 0 auto;
        }
        .suppliers-page-header {
            margin: 0 0 22px;
        }
        .suppliers-page-eyebrow {
            margin: 0 0 6px;
            color: #647d9e;
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.12em;
        }
        .suppliers-page-header h1 {
            margin: 0;
            color: #172033;
            font-size: 2rem;
            font-weight: 700;
        }
        .suppliers-page-subtitle {
            margin: 4px 0 0;
            color: #707b8b;
            font-size: 0.92rem;
        }
        .st-key-suppliers-table-card,
        .st-key-suppliers-form-card {
            margin-top: 18px;
            padding: 18px 20px;
            border: 1px solid #e4e9f1;
            border-radius: 14px;
            background: #fff;
            box-shadow: 0 5px 16px rgba(27, 45, 75, 0.06);
        }
        .st-key-suppliers-table-card [data-testid="stDataFrame"] {
            border: 0;
        }
        .st-key-suppliers-form-card [data-testid="stTabs"] button[role="tab"] {
            color: #6d7786;
            font-size: 0.86rem;
        }
        .st-key-suppliers-form-card [data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
            color: #d65b54;
        }
        .st-key-suppliers-form-card [data-testid="stTabHighlight"] {
            background: #e26057;
        }
        .st-key-suppliers-form-card [data-testid="stForm"] {
            padding: 8px 0 0;
            border: 0;
            background: transparent;
        }
        .st-key-suppliers-form-card [data-testid="stTextInput"] input,
        .st-key-suppliers-form-card [data-testid="stTextArea"] textarea,
        .st-key-suppliers-form-card [data-testid="stSelectbox"] input {
            border: 1px solid #d8dee8;
            border-radius: 8px;
            background: #eef1f5;
            color: #202a39;
        }
        .st-key-suppliers-form-card [data-testid="stFormSubmitButton"] button {
            min-height: 38px;
            border: 0;
            border-radius: 8px;
            background: #f15c50;
            color: #fff;
            font-weight: 600;
        }
        .st-key-suppliers-form-card [data-testid="stFormSubmitButton"] button:hover {
            background: #df4d43;
            color: #fff;
        }
        .st-key-suppliers-form-card [data-testid="stButton"] button {
            border-radius: 8px;
        }
        @media (max-width: 760px) {
            [data-testid="stMainBlockContainer"] {
                padding: 1.3rem 1rem 2rem;
            }
            .st-key-suppliers-table-card,
            .st-key-suppliers-form-card {
                padding: 14px 12px;
            }
            .st-key-suppliers-form-card [data-testid="stForm"] [data-testid="stHorizontalBlock"] {
                flex-direction: column;
            }
            .st-key-suppliers-form-card [data-testid="stForm"] [data-testid="stColumn"] {
                min-width: 100% !important;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    with st.container(key="suppliers-page"):
        st.markdown(
            """
            <div class="suppliers-page-header">
              <p class="suppliers-page-eyebrow">INVENTORY MANAGEMENT</p>
              <h1>Suppliers</h1>
              <p class="suppliers-page-subtitle">Manage your vendors, contacts, and delivery addresses.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        try:
            suppliers = get_suppliers(token)
        except APIError as error:
            st.error(error.detail)
            return

        with st.container(key="suppliers-table-card"):
            if suppliers:
                st.dataframe(
                    pd.DataFrame(suppliers),
                    width="stretch",
                    hide_index=True,
                    column_config={
                        "id": st.column_config.NumberColumn("ID", format="%d"),
                        "name": st.column_config.TextColumn("Name"),
                        "phone": st.column_config.TextColumn("Phone"),
                        "email": st.column_config.TextColumn("Email"),
                        "address": st.column_config.TextColumn("Address"),
                    },
                )
            else:
                st.info("No suppliers yet. Add one below.")

        with st.container(key="suppliers-form-card"):
            create_tab, manage_tab = st.tabs(["Add supplier", "Edit or delete"])

            with create_tab:
                with st.form("create_supplier_form"):
                    name = st.text_input("Supplier name")
                    phone_column, email_column = st.columns(2)
                    with phone_column:
                        phone = st.text_input("Phone")
                    with email_column:
                        email = st.text_input("Email")
                    address = st.text_area("Address")
                    submitted = st.form_submit_button("Add supplier")
                if submitted:
                    try:
                        create_supplier(
                            {
                                "name": name.strip(),
                                "phone": phone.strip() or None,
                                "email": email.strip() or None,
                                "address": address.strip() or None,
                            },
                            token,
                        )
                    except APIError as error:
                        st.error(error.detail)
                    else:
                        st.success("Supplier added.")
                        st.rerun()

            with manage_tab:
                if not suppliers:
                    st.info("Add a supplier before editing or deleting.")
                    return
                selected = st.selectbox(
                    "Choose a supplier",
                    suppliers,
                    format_func=lambda item: f"{item['name']} (ID {item['id']})",
                    key="supplier_to_manage",
                )
                with st.form("update_supplier_form"):
                    name = st.text_input("Name", value=selected["name"])
                    phone_column, email_column = st.columns(2)
                    with phone_column:
                        phone = st.text_input(
                            "Phone",
                            value=selected["phone"] or "",
                        )
                    with email_column:
                        email = st.text_input(
                            "Email",
                            value=selected["email"] or "",
                        )
                    address = st.text_area(
                        "Address",
                        value=selected["address"] or "",
                    )
                    submitted = st.form_submit_button("Save changes")
                if submitted:
                    try:
                        update_supplier(
                            selected["id"],
                            {
                                "name": name.strip(),
                                "phone": phone.strip() or None,
                                "email": email.strip() or None,
                                "address": address.strip() or None,
                            },
                            token,
                        )
                    except APIError as error:
                        st.error(error.detail)
                    else:
                        st.success("Supplier updated.")
                        st.rerun()

                if st.button("Delete supplier", type="secondary"):
                    try:
                        delete_supplier(selected["id"], token)
                    except APIError as error:
                        st.error(error.detail)
                    else:
                        st.success("Supplier deleted.")
                        st.rerun()