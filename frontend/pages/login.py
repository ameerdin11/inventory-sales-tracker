import streamlit as st

from services.api_client import APIError
from services.auth_session import save_access_token
from services.auth_service import login_user


def show_login(cookie_manager):
    st.subheader("Login")
    st.markdown(
        '<p class="auth-form-subtitle">Enter your credentials to access your warehouse workspace.</p>',
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div class="auth-workspace-note">
          <span class="auth-workspace-note-mark">✓</span>
          <span>Warehouse inventory workspace</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.form("login_form"):
        email = st.text_input("Email address", placeholder="name@company.com")
        password = st.text_input("Password", type="password", placeholder="Enter your password")
        submitted = st.form_submit_button("Login", use_container_width=True)

    if submitted:
        if not email.strip() or not password:
            st.error("Enter your email and password.")
            return

        try:
            response = login_user({"email": email.strip(), "password": password})
        except APIError as error:
            st.error(error.detail)
            return

        token = response["access_token"]
        save_access_token(cookie_manager, token)
        st.session_state["token"] = token
        st.session_state["logout_requested"] = False