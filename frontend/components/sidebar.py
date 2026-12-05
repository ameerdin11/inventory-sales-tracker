import streamlit as st

from services.auth_session import clear_saved_access_token


PAGES = [
    "Dashboard",
    "Categories",
    "Suppliers",
    "Products",
    "Stock Movements",
    "Sales",
    "Profile",
]

PAGE_ICONS = {
    "Dashboard": "dashboard",
    "Categories": "category",
    "Suppliers": "groups",
    "Products": "inventory_2",
    "Stock Movements": "sync_alt",
    "Sales": "shopping_cart",
    "Profile": "account_circle",
}


def show_sidebar(user: dict, cookie_manager) -> str | None:
    st.markdown(
        """
        <style>
        [data-testid="stSidebar"] {
            background: #101a2b;
            border-right: 0;
        }
        [data-testid="stSidebar"] [data-testid="stSidebarContent"] {
            width: calc(100% - 20px);
            height: calc(100vh - 20px);
            margin: 10px;
            overflow: hidden;
            border: 1px solid #203958;
            border-radius: 18px;
            background: linear-gradient(160deg, #10213b 0%, #0b172b 100%);
            box-sizing: border-box;
        }
        [data-testid="stSidebar"] [data-testid="stSidebarHeader"] {
            position: relative;
            height: 0 !important;
            min-height: 0 !important;
            padding: 0 8px;
            overflow: visible;
            background: transparent;
        }
        [data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] {
            position: absolute;
            top: 4px;
            right: 8px;
            z-index: 2;
        }
        [data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] button {
            border-radius: 8px;
            color: #8092ad !important;
        }
        [data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] button:hover {
            background: #1b2b44 !important;
        }
        [data-testid="stSidebar"] [data-testid="stSidebarNav"] {
            display: none !important;
        }
        [data-testid="stSidebarUserContent"] {
            height: calc(100vh - 37px);
            overflow-y: auto;
            padding: 10px 12px 14px;
            scrollbar-width: none;
        }
        [data-testid="stSidebarUserContent"]::-webkit-scrollbar {
            display: none;
        }
        [data-testid="stSidebarUserContent"] > div > [data-testid="stVerticalBlock"] {
            min-height: 100%;
            display: flex;
            flex-direction: column;
            gap: 0.35rem !important;
        }
        .sidebar-brand-mark {
            display: grid;
            width: 34px;
            height: 34px;
            place-items: center;
            border-radius: 10px;
            background: #071326;
            color: #f3f6fb;
        }
        .sidebar-brand-mark svg {
            width: 19px;
            height: 19px;
            fill: none;
            stroke: currentColor;
            stroke-linecap: round;
            stroke-linejoin: round;
            stroke-width: 1.7;
        }
        [data-testid="stSidebarUserContent"] h1 {
            margin: 0.55rem 0 0.15rem;
            color: #f1f4f9;
            font-size: 1.02rem;
            font-weight: 650;
        }
        [data-testid="stSidebarUserContent"] [data-testid="stCaptionContainer"] p {
            margin-bottom: 2rem;
            color: #8291a8;
            font-size: 0.74rem;
        }
        [data-testid="stSidebar"] [data-testid="stRadioGroup"] {
            display: flex;
            width: 100%;
            flex-direction: column;
            gap: 4px;
        }
        [data-testid="stSidebar"] [data-testid="stRadio"] {
            width: 100%;
        }
        [data-testid="stSidebar"] [data-testid="stRadioGroup"] > div {
            width: 100%;
            margin: 0;
        }
        [data-testid="stSidebar"] [data-testid="stRadioOption"] {
            display: flex;
            min-height: 38px;
            width: 100%;
            align-items: center;
            padding: 0 11px;
            border: 1px solid transparent;
            border-radius: 9px;
            background: transparent;
            color: #8190a8;
            box-sizing: border-box;
            transition: background 120ms ease, color 120ms ease;
        }
        [data-testid="stSidebar"] [data-testid="stRadioOption"] > div {
            display: flex;
            width: 100%;
            align-items: center;
            gap: 10px;
        }
        [data-testid="stSidebar"] [data-testid="stRadioOption"] > div > div:first-child {
            display: none;
        }
        [data-testid="stSidebar"] [data-testid="stRadioOption"] p {
            margin: 0;
            color: inherit;
            font-size: 0.85rem;
            font-weight: 500;
        }
        [data-testid="stSidebar"] [data-testid="stRadioOption"] [data-testid="stIconMaterial"] {
            color: #8292aa !important;
            font-size: 18px;
        }
        [data-testid="stSidebar"] [data-testid="stRadioOption"]:hover:not([data-selected="true"]) {
            background: #1b2a40;
            color: #d7dfeb;
        }
        [data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"] {
            background: linear-gradient(110deg, #ff6a5e 0%, #f45149 100%);
            box-shadow: 0 5px 13px rgba(238, 82, 72, 0.24);
            color: #fff;
        }
        [data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"] p,
        [data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"] [data-testid="stIconMaterial"] {
            color: #fff !important;
        }
        [data-testid="stSidebar"] [data-testid="stSidebarUserContent"] hr {
            margin: 0 0 12px;
            border-color: #24334a;
        }
        .st-key-sidebar-footer {
            margin-top: auto;
            margin-bottom: 8px;
        }
        .st-key-sidebar-footer [data-testid="stButton"] button {
            min-height: 36px;
            border: 1px solid #743340;
            border-radius: 999px;
            background: transparent;
            color: #f35e6a;
            font-size: 0.82rem;
        }
        .st-key-sidebar-footer [data-testid="stButton"] button:hover {
            border-color: #a04450;
            background: rgba(243, 94, 106, 0.08);
            color: #ff7b83;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    with st.sidebar:
        st.markdown(
            """
            <div class="sidebar-brand-mark" aria-hidden="true">
              <svg viewBox="0 0 24 24">
                <path d="m12 3 8 4.3v9.4L12 21l-8-4.3V7.3L12 3Z"/>
                <path d="m4 7.3 8 4.4 8-4.4M12 11.7V21M8 5.2l8 4.4"/>
              </svg>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.title("Inventory Tracker")
        st.caption(f"Signed in as {user['name']}")
        page = st.radio(
            "Navigation",
            PAGES,
            format_func=lambda item: f":material/{PAGE_ICONS[item]}: {item}",
            label_visibility="collapsed",
            width="stretch",
        )

        with st.container(key="sidebar-footer"):
            st.divider()
            if st.button(
                "Log out",
                icon=":material/logout:",
                width="stretch",
            ):
                cookie_cleared = clear_saved_access_token(cookie_manager)
                st.session_state.pop("token", None)
                st.session_state.pop("user", None)
                st.session_state["logout_requested"] = True
                if not cookie_cleared:
                    st.rerun()
                return None

    return page