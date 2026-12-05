import streamlit as st

from services.api_client import APIError
from services.auth_service import register_user


def show_register():
    st.subheader("Sign Up")
    st.markdown(
        '<p class="auth-form-subtitle">Create an account to manage your inventory workspace.</p>',
        unsafe_allow_html=True,
    )

    with st.form("register_form"):
        name = st.text_input("Name", placeholder="Your name")
        email = st.text_input("Email", placeholder="name@company.com")
        password = st.text_input(
            "Password", type="password", placeholder="Create a password"
        )
        confirm_password = st.text_input(
            "Confirm password",
            type="password",
            placeholder="Re-enter your password",
        )
        submitted = st.form_submit_button("Sign Up", use_container_width=True)

    if not submitted:
        return
    if not name.strip() or not email.strip() or not password:
        st.error("Complete all fields.")
        return
    if password != confirm_password:
        st.error("Passwords do not match.")
        return

    try:
        register_user(
            {
                "name": name.strip(),
                "email": email.strip(),
                "password": password,
            }
        )
    except APIError as error:
        st.error(error.detail)
        return

    st.success("Account created. You can now log in.")
    st.session_state["auth_page"] = "Log in"
    st.rerun()
