import sys
import uuid
from pathlib import Path
import streamlit as st

APP_DIR = Path(__file__).resolve().parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

from utils.api_client import create_user, get_api_token, login_user

st.set_page_config(
    page_title="Adaptive RAG — Sign In",
    page_icon="🧠",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# Hide the multipage sidebar navigation on the login/home screen
st.markdown(
    """
    <style>
    [data-testid="stSidebar"], [data-testid="collapsedControl"] {
        display: none;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

if st.session_state.get("authenticated") or st.session_state.get("guest_mode"):
    st.switch_page("pages/chat.py")

st.title("🧠 Adaptive RAG Assistant")
st.caption("Rust Actix-Web Auth Gateway • FastAPI LangGraph Engine • FAISS & MongoDB")

if st.session_state.pop("signup_success", False):
    st.success("Account creation succeeded! Now you can sign in.")

tab_login, tab_register = st.tabs(["Sign In", "Create Account"])

with tab_login:
    with st.form("login_form"):
        username = st.text_input("Username", placeholder="e.g., alice")
        password = st.text_input("Password", type="password")
        if st.form_submit_button("Sign In", type="primary", use_container_width=True):
            with st.spinner("Server is waking up from a cold start — please hold on for up to 2 minutes..."):
                api_token = get_api_token()
                jwt = login_user(username, password, api_token) if api_token else None
            if jwt:
                st.session_state.authenticated = True
                st.session_state.username = username
                st.session_state.session_id = f"user-{username}"
                st.session_state.api_token = api_token
                st.session_state.jwt_token = jwt
                st.switch_page("pages/chat.py")
            else:
                st.error("Invalid credentials or server unavailable.")

with tab_register:
    with st.form("register_form", clear_on_submit=True):
        new_user = st.text_input("Choose Username")
        new_pass = st.text_input("Choose Password", type="password")
        if st.form_submit_button("Create Account", use_container_width=True):
            if not new_user.strip() or not new_pass.strip():
                st.warning("Username and password are required.")
            else:
                with st.spinner("Server is waking up from a cold start — please hold on for up to 2 minutes..."):
                    api_token = get_api_token()
                    created = (
                        create_user(new_user.strip(), new_pass, api_token)
                        if api_token
                        else False
                    )
                if created:
                    st.session_state.signup_success = True
                    st.rerun()
                else:
                    st.error("Registration failed or username already exists.")

st.divider()
if st.button("🚀 Continue as Guest (Instant Demo)", use_container_width=True):
    st.session_state.guest_mode = True
    st.session_state.username = "Guest"
    st.session_state.session_id = f"guest-{uuid.uuid4().hex[:8]}"
    st.session_state.api_token = None
    st.session_state.jwt_token = None
    st.switch_page("pages/chat.py")