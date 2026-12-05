import pandas as pd
import streamlit as st

from services.api_client import APIError
from services.category_service import (
    create_category,
    delete_category,
    get_categories,
    update_category,
)


def show_categories(token: str):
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
        .st-key-categories-page {
            max-width: 1320px;
            margin: 0 auto;
        }
        .categories-page-header {
            margin: 0 0 22px;
        }
        .categories-page-eyebrow {
            margin: 0 0 6px;
            color: #647d9e;
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.12em;
        }
        .categories-page-header h1 {
            margin: 0;
            color: #172033;
            font-size: 2rem;
            font-weight: 700;
        }
        .categories-page-subtitle {
            margin: 4px 0 0;
            color: #707b8b;
            font-size: 0.92rem;
        }
        .st-key-categories-table-card,
        .st-key-categories-form-card {
            margin-top: 18px;
            padding: 18px 20px;
            border: 1px solid #e4e9f1;
            border-radius: 14px;
            background: #fff;
            box-shadow: 0 5px 16px rgba(27, 45, 75, 0.06);
        }
        .st-key-categories-table-card [data-testid="stDataFrame"] {
            border: 0;
        }
        .st-key-categories-form-card [data-testid="stTabs"] button[role="tab"] {
            color: #6d7786;
            font-size: 0.86rem;
        }
        .st-key-categories-form-card [data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
            color: #d65b54;
        }
        .st-key-categories-form-card [data-testid="stTabHighlight"] {
            background: #e26057;
        }
        .st-key-categories-form-card [data-testid="stForm"] {
            padding: 8px 0 0;
            border: 0;
            background: transparent;
        }
        .st-key-categories-form-card [data-testid="stTextInput"] input,
        .st-key-categories-form-card [data-testid="stTextArea"] textarea,
        .st-key-categories-form-card [data-testid="stSelectbox"] input {
            border: 1px solid #d8dee8;
            border-radius: 8px;
            background: #eef1f5;
            color: #202a39;
        }
        .st-key-categories-form-card [data-testid="stFormSubmitButton"] button {
            min-height: 38px;
            border: 0;
            border-radius: 8px;
            background: #f15c50;
            color: #fff;
            font-weight: 600;
        }
        .st-key-categories-form-card [data-testid="stFormSubmitButton"] button:hover {
            background: #df4d43;
            color: #fff;
        }
        .st-key-categories-form-card [data-testid="stButton"] button {
            border-radius: 8px;
        }
        @media (max-width: 760px) {
            [data-testid="stMainBlockContainer"] {
                padding: 1.3rem 1rem 2rem;
            }
            .st-key-categories-table-card,
            .st-key-categories-form-card {
                padding: 14px 12px;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    with st.container(key="categories-page"):
        st.markdown(
            """
            <div class="categories-page-header">
              <p class="categories-page-eyebrow">INVENTORY MANAGEMENT</p>
              <h1>Categories</h1>
              <p class="categories-page-subtitle">Organize and manage your product groups.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        try:
            categories = get_categories(token)
        except APIError as error:
            st.error(error.detail)
            return

        with st.container(key="categories-table-card"):
            if categories:
                st.dataframe(
                    pd.DataFrame(categories),
                    width="stretch",
                    hide_index=True,
                    column_config={
                        "id": st.column_config.NumberColumn("ID", format="%d"),
                        "name": st.column_config.TextColumn("Name"),
                        "description": st.column_config.TextColumn("Description"),
                    },
                )
            else:
                st.info("No categories yet. Add one below.")

        with st.container(key="categories-form-card"):
            create_tab, manage_tab = st.tabs(["Add category", "Edit or delete"])

            with create_tab:
                with st.form("create_category_form"):
                    name = st.text_input("Category name")
                    description = st.text_area("Description")
                    submitted = st.form_submit_button("Add category")
                if submitted:
                    try:
                        create_category(
                            {
                                "name": name.strip(),
                                "description": description.strip() or None,
                            },
                            token,
                        )
                    except APIError as error:
                        st.error(error.detail)
                    else:
                        st.success("Category added.")
                        st.rerun()

            with manage_tab:
                if not categories:
                    st.info("Add a category before editing or deleting.")
                    return
                selected = st.selectbox(
                    "Choose a category",
                    categories,
                    format_func=lambda item: f"{item['name']} (ID {item['id']})",
                    key="category_to_manage",
                )
                with st.form("update_category_form"):
                    name = st.text_input("Name", value=selected["name"])
                    description = st.text_area(
                        "Description",
                        value=selected["description"] or "",
                    )
                    submitted = st.form_submit_button("Save changes")
                if submitted:
                    try:
                        update_category(
                            selected["id"],
                            {
                                "name": name.strip(),
                                "description": description.strip() or None,
                            },
                            token,
                        )
                    except APIError as error:
                        st.error(error.detail)
                    else:
                        st.success("Category updated.")
                        st.rerun()

                if st.button("Delete category", type="secondary"):
                    try:
                        delete_category(selected["id"], token)
                    except APIError as error:
                        st.error(error.detail)
                    else:
                        st.success("Category deleted.")
                        st.rerun()