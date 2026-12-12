import sys
import uuid
from pathlib import Path
import streamlit as st

APP_DIR = Path(__file__).resolve().parents[1]
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

from utils.api_client import document_upload_rag, query_backend

st.set_page_config(
    page_title="Adaptive RAG Assistant",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Redirect to home if neither authenticated nor in guest mode
if not st.session_state.get("authenticated") and not st.session_state.get("guest_mode"):
    st.switch_page("home.py")

if "session_id" not in st.session_state:
    st.session_state.session_id = f"guest-{uuid.uuid4().hex[:8]}"
if "messages" not in st.session_state:
    st.session_state.messages = []
if "uploaded_doc_name" not in st.session_state:
    st.session_state.uploaded_doc_name = None
if "uploaded_doc_desc" not in st.session_state:
    st.session_state.uploaded_doc_desc = None

st.markdown(
    """
    <style>
    /* Hide Streamlit's default multipage navigation list */
    [data-testid="stSidebarNav"] {
        display: none;
    }
    .block-container {
        max-width: 840px;
        padding-top: 2rem;
        padding-bottom: 5rem;
    }
    [data-testid="stChatMessage"] {
        border-radius: 12px;
        padding: 0.75rem 1rem;
        margin-bottom: 0.5rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def handle_user_prompt(prompt_text: str) -> None:
    st.session_state.messages.append({"role": "user", "content": prompt_text})
    with st.chat_message("user", avatar=":material/person:"):
        st.markdown(prompt_text)

    with st.chat_message("assistant", avatar=":material/smart_toy:"):
        with st.spinner("Thinking and routing query..."):
            response = query_backend(
                prompt_text,
                st.session_state.session_id,
                api_token=st.session_state.get("api_token"),
                jwt_token=st.session_state.get("jwt_token"),
            )
        st.markdown(response)
    st.session_state.messages.append({"role": "assistant", "content": response})


with st.sidebar:
    # Top-left Log Out button
    if st.button("Log Out", icon=":material/logout:", use_container_width=True):
        for key in [
            "authenticated",
            "guest_mode",
            "username",
            "session_id",
            "api_token",
            "jwt_token",
            "messages",
        ]:
            st.session_state.pop(key, None)
        st.switch_page("home.py")

    st.title("🧠 Adaptive RAG")
    username = st.session_state.get("username", "Guest")
    auth_mode = (
        "Rust BFF (JWT)" if st.session_state.get("authenticated") else "Guest Mode"
    )
    st.markdown(f"Signed in as :red[**{username}**] • {auth_mode}")

    if st.session_state.uploaded_doc_name:
        st.badge(f"Indexed: {st.session_state.uploaded_doc_name}", color="green")
        if st.session_state.uploaded_doc_desc:
            st.caption(st.session_state.uploaded_doc_desc)
    else:
        st.badge("No document indexed", color="gray")

    st.divider()
    st.subheader("Upload Knowledge Base")
    with st.form("upload_form", clear_on_submit=True):
        uploaded_file = st.file_uploader(
            "Choose a file",
            type=["pdf", "txt", "docx"],
            help="Upload PDF, TXT, or DOCX files to index into FAISS.",
        )
        doc_description = st.text_input(
            "Document Description",
            placeholder="e.g., Course syllabus or API spec",
            help="Helps the LangGraph router decide when to search this document.",
        )
        submitted = st.form_submit_button(
            "Upload & Index", type="primary", use_container_width=True
        )
        if submitted:
            if not uploaded_file:
                st.warning("Please select a file first.")
            elif not doc_description.strip():
                st.warning("Please provide a short description.")
            else:
                with st.spinner("Processing and indexing document..."):
                    ok = document_upload_rag(uploaded_file, doc_description.strip())
                if ok:
                    st.session_state.uploaded_doc_name = uploaded_file.name
                    st.session_state.uploaded_doc_desc = doc_description.strip()
                    st.success(f"Indexed '{uploaded_file.name}'!")
                    st.rerun()
                else:
                    st.error("Upload failed. Please verify backend status and retry.")

    st.divider()
    if st.button("New Conversation", icon=":material/add:", use_container_width=True):
        st.session_state.messages = []
        if not st.session_state.get("authenticated"):
            st.session_state.session_id = f"guest-{uuid.uuid4().hex[:8]}"
        st.rerun()


st.header("Adaptive RAG Assistant")
st.caption(
    "Dynamically routes between your uploaded documents (FAISS), live web search (Tavily), and LLM reasoning (OpenRouter)."
)

if not st.session_state.messages:
    st.info(
        "Upload a document in the sidebar or click a starter prompt below to begin."
    )
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("Summarize my uploaded document", use_container_width=True):
            handle_user_prompt("Summarize the key points from my uploaded document.")
            st.rerun()
    with col2:
        if st.button("What are the latest AI news?", use_container_width=True):
            handle_user_prompt(
                "What are the biggest AI engineering headlines this week?"
            )
            st.rerun()
    with col3:
        if st.button("Explain Adaptive RAG", use_container_width=True):
            handle_user_prompt(
                "How does Adaptive RAG route queries compared to standard RAG?"
            )
            st.rerun()

for msg in st.session_state.messages:
    avatar = ":material/person:" if msg["role"] == "user" else ":material/smart_toy:"
    with st.chat_message(msg["role"], avatar=avatar):
        st.markdown(msg["content"])

if user_input := st.chat_input(
    "Ask anything about your documents, the web, or general topics..."
):
    handle_user_prompt(user_input)
