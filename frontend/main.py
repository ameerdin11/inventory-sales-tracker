from pathlib import Path

import extra_streamlit_components as stx
import streamlit as st

from components.sidebar import show_sidebar
from pages.categories import show_categories
from pages.dashboard import show_dashboard
from pages.login import show_login
from pages.products import show_products
from pages.profile import show_profile
from pages.register import show_register
from pages.sales import show_sales
from pages.stock_movements import show_stock_movements
from pages.suppliers import show_suppliers
from services.api_client import APIError
from services.auth_session import (
    clear_saved_access_token,
    get_saved_access_token,
)
from services.auth_service import get_profile

AUTH_IMAGE_PATH = Path(__file__).resolve().parent / "assets" / "warehouse-login.png"

st.set_page_config(
    page_title="Inventory and Sales Tracker",
    page_icon="📦",
    layout="wide",
)

st.markdown(
    """
    <style>
    .block-container { padding-top: 2rem; }
    [data-testid="stMetric"] {
        background: #f1f5f9;
        border: 1px solid #dbe3ee;
        border-radius: 12px;
        padding: 16px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

cookie_manager = stx.CookieManager(key="auth-cookie-manager")

if "token" not in st.session_state:
    st.session_state["token"] = None
if "logout_requested" not in st.session_state:
    st.session_state["logout_requested"] = False
if not st.session_state["token"] and not st.session_state["logout_requested"]:
    st.session_state["token"] = get_saved_access_token(cookie_manager)
if "auth_page" not in st.session_state:
    st.session_state["auth_page"] = "Log in"

token = st.session_state["token"]
if not token:
    if st.session_state["auth_page"] in ("Log in", "Register"):
        st.markdown(
            """
            <style>
            [data-testid="stSidebar"],
            [data-testid="stSidebarCollapsedControl"] {
                display: none !important;
            }
            [data-testid="stHeader"] { display: none; }
            [data-testid="stAppViewContainer"] {
                background: #181d24;
            }
            [data-testid="stMain"] { margin-left: 0; }
            [data-testid="stMainBlockContainer"] {
                max-width: 1200px;
                padding: clamp(24px, 6vh, 52px) 18px;
            }
            .st-key-auth-card {
                width: min(92vw, 1120px);
                max-width: 1120px;
                margin: 0 auto;
                overflow: hidden;
                border: 1px solid rgba(255, 255, 255, 0.72);
                border-radius: 16px;
                background: #fff;
                box-shadow: 0 24px 70px rgba(0, 0, 0, 0.34);
            }
            .st-key-auth-card [data-testid="stHorizontalBlock"] {
                gap: 0 !important;
                align-items: stretch;
            }
            .st-key-auth-card [data-testid="stColumn"] {
                min-height: 580px;
                padding: 0;
            }
            .st-key-auth-card [data-testid="stColumn"]:first-child {
                position: relative;
                overflow: hidden;
                background: #1b2532;
            }
            .st-key-auth-card [data-testid="stColumn"]:first-child .stElementContainer:has(.auth-hero-overlay) {
                position: static !important;
            }
            .st-key-auth-card [data-testid="stColumn"]:first-child::after {
                position: absolute;
                z-index: 1;
                inset: 0;
                background: linear-gradient(
                    180deg,
                    rgba(12, 19, 29, 0.5) 0%,
                    rgba(12, 19, 29, 0.2) 42%,
                    rgba(12, 19, 29, 0.83) 100%
                );
                content: "";
                pointer-events: none;
            }
            .st-key-auth-card [data-testid="stColumn"]:last-child {
                display: flex;
                flex-direction: column;
                justify-content: center;
                padding: 38px 52px;
                background: #fff;
            }
            .st-key-auth-card [data-testid="stColumn"]:first-child [data-testid="stImage"] {
                width: 100%;
            }
            .st-key-auth-card [data-testid="stColumn"]:first-child [data-testid="stImage"] img {
                display: block;
                width: 100%;
                height: 580px;
                object-fit: cover;
                object-position: center;
            }
            .auth-hero-overlay {
                position: absolute;
                z-index: 2;
                inset: 22px 24px 26px;
                display: flex;
                flex-direction: column;
                justify-content: space-between;
                color: #fff;
                pointer-events: none;
            }
            .auth-hero-top {
                display: flex;
                align-items: center;
                justify-content: space-between;
                gap: 10px;
            }
            .auth-brand {
                display: inline-flex;
                align-items: center;
                gap: 9px;
                padding: 7px 11px;
                border: 1px solid rgba(255, 255, 255, 0.15);
                border-radius: 11px;
                background: rgba(15, 20, 29, 0.76);
                color: #fff;
                font-size: 0.84rem;
                font-weight: 700;
            }
            .auth-brand-mark {
                display: inline-flex;
                width: 27px;
                height: 27px;
                align-items: center;
                justify-content: center;
                border-radius: 8px;
                background: #f04f4f;
                color: #fff;
                font-size: 0.72rem;
                font-weight: 800;
            }
            .auth-live-pill {
                display: inline-flex;
                align-items: center;
                gap: 7px;
                padding: 7px 10px;
                border: 1px solid rgba(255, 255, 255, 0.14);
                border-radius: 999px;
                background: rgba(15, 20, 29, 0.76);
                color: #f1f5f9;
                font-size: 0.68rem;
                font-weight: 600;
                white-space: nowrap;
            }
            .auth-live-dot {
                width: 7px;
                height: 7px;
                border-radius: 50%;
                background: #42d392;
                box-shadow: 0 0 9px rgba(66, 211, 146, 0.65);
            }
            .auth-hero-tag {
                display: inline-block;
                margin: 0 0 12px;
                padding: 6px 9px;
                border: 1px solid rgba(255, 193, 7, 0.4);
                border-radius: 7px;
                background: rgba(180, 119, 0, 0.3);
                color: #ffe083;
                font-size: 0.66rem;
                font-weight: 700;
                letter-spacing: 0.08em;
            }
            .auth-hero-copy h2 {
                max-width: 460px;
                margin: 0 0 9px;
                color: #fff;
                font-size: clamp(1.3rem, 2.2vw, 1.65rem);
                font-weight: 700;
                line-height: 1.28;
            }
            .auth-hero-copy p {
                max-width: 440px;
                margin: 0;
                color: rgba(244, 247, 252, 0.9);
                font-size: 0.84rem;
                line-height: 1.55;
            }
            .st-key-auth-card h3 {
                margin: 0 0 4px;
                color: #172033;
                font-size: 1.65rem;
                font-weight: 700;
                text-align: center;
            }
            .auth-form-subtitle {
                margin: 0 0 20px;
                color: #6b7890;
                font-size: 0.86rem;
                line-height: 1.45;
                text-align: center;
            }
            .auth-workspace-note {
                display: flex;
                align-items: center;
                gap: 10px;
                margin: 0 0 19px;
                padding: 11px 13px;
                border: 1px solid #e1e8f2;
                border-radius: 10px;
                background: #f8fafd;
                color: #45546b;
                font-size: 0.78rem;
            }
            .auth-workspace-note-mark {
                display: inline-flex;
                width: 25px;
                height: 25px;
                flex: 0 0 25px;
                align-items: center;
                justify-content: center;
                border-radius: 8px;
                background: #e8f0ff;
                color: #2563eb;
                font-size: 0.78rem;
                font-weight: 700;
            }
            .st-key-auth-card [data-testid="stForm"] {
                padding: 0;
                border: 0;
                background: transparent;
            }
            .st-key-auth-card [data-testid="stForm"] [data-testid="stVerticalBlock"] {
                gap: 0.72rem !important;
            }
            .st-key-auth-card label,
            .st-key-auth-card [data-testid="stWidgetLabel"] {
                color: #263248;
                font-size: 0.8rem;
                font-weight: 500;
            }
            .st-key-auth-card [data-testid="stTextInput"] input {
                min-height: 43px;
                border: 1px solid #dce4ef;
                border-radius: 9px;
                background: #f0f4fa;
                color: #172033;
            }
            .st-key-auth-card input[type="password"]::-ms-reveal,
            .st-key-auth-card input[type="password"]::-ms-clear {
                display: none;
            }
            .st-key-auth-card input[type="password"]::-webkit-reveal {
                display: none;
            }
            .st-key-auth-card [data-testid="stTextInput"] button {
                border: 0 !important;
                background: #f0f4fa !important;
                color: #64748b !important;
            }
            .st-key-auth-card [data-testid="stTextInput"] input:focus {
                border-color: #2864e8;
                box-shadow: 0 0 0 1px #2864e8;
            }
            .st-key-auth-card [data-testid="stFormSubmitButton"] button {
                min-height: 42px;
                border: 0;
                border-radius: 9px;
                background: #2864e8;
                color: #fff;
                font-size: 0.92rem;
                font-weight: 600;
                box-shadow: 0 3px 8px rgba(40, 100, 232, 0.2);
            }
            .st-key-auth-card [data-testid="stFormSubmitButton"] button:hover {
                background: #1f55ce;
                color: #fff;
            }
            .auth-switch-text {
                margin: 15px 0 0;
                color: #69768c;
                font-size: 0.82rem;
                text-align: center;
            }
            .st-key-auth-card [data-testid="stButton"] button {
                border: 0;
                background: transparent;
                color: #2864e8;
                font-size: 0.82rem;
                text-decoration: underline;
            }
            .st-key-auth-card [data-testid="stButton"] button:hover {
                color: #1f55ce;
            }
            @media (max-width: 760px) {
                [data-testid="stMainBlockContainer"] {
                    padding: 12px 8px;
                }
                .st-key-auth-card {
                    width: min(98vw, 660px);
                    max-width: 660px;
                }
                .st-key-auth-card [data-testid="stHorizontalBlock"] {
                    flex-direction: column !important;
                }
                .st-key-auth-card [data-testid="stColumn"] {
                    flex: 0 0 100% !important;
                    width: 100% !important;
                    max-width: 100% !important;
                    min-width: 100% !important;
                    padding: 0;
                }
                .st-key-auth-card [data-testid="stColumn"]:first-child {
                    height: 240px;
                    min-height: 240px;
                }
                .st-key-auth-card [data-testid="stColumn"]:last-child {
                    min-height: auto;
                    padding: 22px 18px 26px;
                }
                .st-key-auth-card [data-testid="stColumn"]:last-child [data-testid="stVerticalBlock"] {
                    max-width: 290px;
                    margin: 0 auto;
                }
                .st-key-auth-card [data-testid="stColumn"]:first-child [data-testid="stImage"] {
                    height: 240px;
                    min-height: 240px;
                }
                .st-key-auth-card [data-testid="stColumn"]:first-child [data-testid="stImage"] img {
                    height: 240px;
                }
                .auth-hero-overlay {
                    inset: 18px 22px 18px;
                }
                .auth-brand {
                    padding: 6px 8px;
                    font-size: 0.73rem;
                }
                .auth-live-pill {
                    padding: 6px 8px;
                    font-size: 0.62rem;
                }
                .auth-hero-copy h2 {
                    font-size: 1.2rem;
                }
                .auth-hero-copy p {
                    font-size: 0.76rem;
                }
                .auth-form-subtitle {
                    margin-bottom: 14px;
                }
                .auth-workspace-note {
                    margin-bottom: 14px;
                    padding: 8px 10px;
                    font-size: 0.72rem;
                }
            }
            </style>
            """,
            unsafe_allow_html=True,
        )

        with st.container(key="auth-card"):
            hero, form = st.columns([1.08, 0.92], gap=None)
            with hero:
                st.image(str(AUTH_IMAGE_PATH), width="stretch")
                st.markdown(
                    """
                    <div class="auth-hero-overlay">
                      <div class="auth-hero-top">
                        <div class="auth-brand">
                          <span class="auth-brand-mark">IT</span>
                          <span>Inventory Tracker</span>
                        </div>
                        <span class="auth-live-pill">
                          <i class="auth-live-dot"></i>Warehouse workspace
                        </span>
                      </div>
                      <div class="auth-hero-copy">
                        <span class="auth-hero-tag">FLOOR &amp; STOCK OPERATIONS</span>
                        <h2>Keep every SKU visible, from receiving to dispatch.</h2>
                        <p>Track incoming stock, monitor picking, and keep warehouse activity organized in one place.</p>
                      </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with form:
                if st.session_state["auth_page"] == "Register":
                    show_register()
                    st.markdown(
                        "<p class='auth-switch-text'>Already have an account?</p>",
                        unsafe_allow_html=True,
                    )
                    if st.button("Login", key="auth-login-link"):
                        st.session_state["auth_page"] = "Log in"
                        st.rerun()
                else:
                    show_login(cookie_manager)
                    st.markdown(
                        "<p class='auth-switch-text'>Don't have an account?</p>",
                        unsafe_allow_html=True,
                    )
                    if st.button("Sign Up", key="auth-register-link"):
                        st.session_state["auth_page"] = "Register"
                        st.rerun()
    else:
        st.title("Inventory and Sales Tracker")
        st.caption("Manage products, stock, and sales in one place.")
        login_col, register_col = st.columns(2)
        if login_col.button("Log in", use_container_width=True):
            st.session_state["auth_page"] = "Log in"
        if register_col.button("Create account", use_container_width=True):
            st.session_state["auth_page"] = "Register"

        st.divider()
        show_register()
    st.stop()

try:
    user = get_profile(token)
except APIError as error:
    if error.status_code == 401:
        cookie_cleared = clear_saved_access_token(cookie_manager)
        st.session_state.pop("token", None)
        st.session_state.pop("user", None)
        st.session_state["logout_requested"] = True
        st.warning("Your session expired. Please log in again.")
        if not cookie_cleared:
            st.rerun()
        st.stop()
    st.error(error.detail)
    st.stop()

st.session_state["user"] = user
page = show_sidebar(user, cookie_manager)

if page == "Dashboard":
    show_dashboard(token)
elif page == "Categories":
    show_categories(token)
elif page == "Suppliers":
    show_suppliers(token)
elif page == "Products":
    show_products(token)
elif page == "Stock Movements":
    show_stock_movements(token)
elif page == "Sales":
    show_sales(token)
elif page == "Profile":
    show_profile(user)