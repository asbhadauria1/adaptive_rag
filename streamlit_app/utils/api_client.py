import logging
import os
import requests
import streamlit as st

logger = logging.getLogger(__name__)

try:
    PYTHON_BASE_URL = (
        st.secrets.get("PYTHON_BASE_URL")
        or os.getenv("PYTHON_BASE_URL")
        or "https://adaptive-rag-backend-c8m7.onrender.com"
    ).rstrip("/")
    RUST_BFF_URL = (
        st.secrets.get("RUST_BFF_URL") or os.getenv("RUST_BFF_URL") or ""
    ).rstrip("/")
except Exception:
    PYTHON_BASE_URL = os.getenv(
        "PYTHON_BASE_URL", "https://adaptive-rag-backend-c8m7.onrender.com"
    ).rstrip("/")
    RUST_BFF_URL = os.getenv("RUST_BFF_URL", "").rstrip("/")


def get_api_token() -> str | None:
    """Initialize a session API token via POST /api/init on the Rust BFF."""
    if not RUST_BFF_URL:
        return None
    try:
        resp = requests.post(f"{RUST_BFF_URL}/api/init", timeout=130)
        if resp.status_code == 200:
            return resp.json().get("api_token")
    except requests.RequestException as e:
        logger.exception("Failed to initialize Rust BFF token: %s", e)
    return None


def create_user(username: str, password: str, api_token: str) -> bool:
    """Register a user via POST /api/create_user on the Rust BFF."""
    if not RUST_BFF_URL or not api_token:
        return False
    try:
        resp = requests.post(
            f"{RUST_BFF_URL}/api/create_user",
            json={"username": username, "password": password},
            headers={"x-api-token": api_token},
            timeout=130,
        )
        return resp.status_code == 200
    except requests.RequestException as e:
        logger.exception("Create user failed: %s", e)
        return False


def login_user(username: str, password: str, api_token: str) -> str | None:
    """Authenticate via POST /api/login on the Rust BFF and return JWT."""
    if not RUST_BFF_URL or not api_token:
        return None
    try:
        resp = requests.post(
            f"{RUST_BFF_URL}/api/login",
            json={"username": username, "password": password},
            headers={"x-api-token": api_token},
            timeout=130,
        )
        if resp.status_code == 200:
            return resp.json().get("jwt")
    except requests.RequestException as e:
        logger.exception("Login failed: %s", e)
    return None


def query_backend(
    query: str,
    session_id: str,
    api_token: str | None = None,
    jwt_token: str | None = None,
) -> str:
    """Route authenticated queries through Rust BFF (/api/chat) and guest queries directly to Python (/rag/query)."""
    try:
        if RUST_BFF_URL and api_token and jwt_token:
            response = requests.post(
                f"{RUST_BFF_URL}/api/chat",
                json={"query": query},
                headers={
                    "x-api-token": api_token,
                    "Authorization": f"Bearer {jwt_token}",
                },
                timeout=90,
            )
            if response.status_code == 200:
                return response.json().get("answer", "No response returned.")
            return f"Auth/BFF Error ({response.status_code}): {response.text}"

        response = requests.post(
            f"{PYTHON_BASE_URL}/rag/query",
            json={"query": query, "session_id": session_id},
            allow_redirects=False,
            timeout=90,
        )
        if response.status_code == 200:
            return response.json()["result"]["content"]
        return f"Error: {response.status_code}\n{response.text}"
    except requests.RequestException as e:
        logger.exception("Query request failed: %s", e)
        return f"Connection error (backend may be waking up, please retry): {str(e)}"


def document_upload_rag(file, description: str) -> bool:
    """Upload a document directly to the Python RAG backend."""
    headers = {"X-Description": description}
    url = f"{PYTHON_BASE_URL}/rag/documents/upload"
    if file:
        try:
            files = {"file": (file.name, file, file.type)}
            response = requests.post(url, files=files, headers=headers, timeout=90)
            if response.status_code == 200:
                return True
        except requests.RequestException as e:
            logger.exception("Document upload failed: %s", e)
    return False
