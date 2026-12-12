# Adaptive RAG - Agentic AI Chatbot

[![Live Demo](<https://img.shields.io/badge/Live%20Demo-Streamlit%20Cloud-FF4B4B?logo=streamlit&logoColor=white>)](https://adaptive-rag-system.streamlit.app/)
[![Backend API](<https://img.shields.io/badge/API%20Docs-FastAPI%20on%20Render-009688?logo=fastapi&logoColor=white>)](https://adaptive-rag-backend-c8m7.onrender.com/docs)
[![Auth Gateway](<https://img.shields.io/badge/Auth%20BFF-Rust%20Actix--Web-DEA584?logo=rust&logoColor=white>)](https://www.rust-lang.org/)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)
[![LangGraph](https://img.shields.io/badge/LangGraph-0.5.4-orange.svg)](https://python.langchain.com/langgraph/)
[![FAISS](https://img.shields.io/badge/FAISS-VectorDB-purple.svg)](https://github.com/facebookresearch/faiss)

## 📋 Overview

**Adaptive RAG** is an intelligent, end-to-end Retrieval-Augmented Generation (RAG) system powered by agentic AI architecture and a polyglot microservice stack. It combines a **Rust (Actix-Web) Backend-for-Frontend (BFF) authentication gateway**, dynamic query routing, multi-format document retrieval, and LLM reasoning to provide secure, accurate, context-aware answers to user queries.

Instead of running blind vector retrieval on every prompt, the system dynamically adapts its retrieval strategy based on query intent—routing across **uploaded documents (FAISS)**, **general LLM knowledge (OpenRouter)**, or **real-time web search (Tavily)** while persisting both user credentials and per-session chat history in **MongoDB Atlas**.

---

## 🎯 Key Features

### 🔐 Rust Authentication Gateway (Backend-for-Frontend)

- **Actix-Web Security Layer**: Dedicated Rust microservice (`Agentic-BFF`) handling user registration, authentication, and protected query proxying
- **Two-Layer Token Middleware**: Enforces session API tokens (`x-api-token` via `/api/init`) and signed JSON Web Tokens (`Authorization: Bearer <jwt>` via `/api/login`) before forwarding chat requests to the Python RAG service
- **Argon2id Password Hashing**: Industry-standard salted Argon2id password hashing with persistent user storage in **MongoDB Atlas** (`users` collection)
- **Dual Access Modes**: Supports both authenticated user accounts (routed through Rust BFF) and 1-click **Guest Mode** (routed directly to the Python backend)

### 🧠 Intelligent Query Routing

- **Adaptive Classification**: Automatically routes queries to the most appropriate processing pipeline
- **Three Query Types**:
  - **Index**: Queries answerable from uploaded documents
  - **General**: Queries answerable with general knowledge
  - **Search**: Queries requiring real-time web search

### 📚 Advanced RAG Pipeline

- **Document Processing**: Recursive character chunking (`1000` chars / `150` overlap) and LLM-enhanced document descriptions
- **Vector Search**: Fast similarity-based retrieval using **FAISS** (`faiss-cpu`)
- **OpenRouter Cloud Embeddings**: Lightweight OpenRouter API embeddings (`OpenAIEmbeddings` routed via OpenRouter) paired with lazy-loaded singletons to eliminate local PyTorch RAM overhead and run within a 512MB cloud container
- **Relevance Grading & Rewriting**: Evaluates retrieved chunks and refines queries for stronger retrieval accuracy

### 🤖 Agentic AI Architecture

- **LangGraph Workflow**: Stateful orchestration across query analysis, retrieval, web search, and response generation
- **ReAct Framework**: Reasoning and Acting tool-calling loop with dynamic retriever tool descriptions
- **Tool Integration**: Seamless routing between custom document retrieval and Tavily web search

### 💾 State Management

- **MongoDB Atlas Backend**: Persistent asynchronous chat history via `motor` alongside persistent user credentials (`users` collection)
- **Session Isolation**: Independent conversation contexts tracked per authenticated user or guest `session_id`

### 🎨 User Interface

- **Streamlit Web App**: Centered chat layout with custom message cards, quick-start prompt buttons, and live indexed-document status badges
- **Sign In / Create Account & Instant Guest Access**: Clean authentication portal on `home.py` with auto-clearing registration forms and 1-click **Continue as Guest** demo access
- **Multi-Format File Support**: Upload **PDF, TXT, and DOCX** documents directly from the sidebar

### ⚡ API-First Architecture

- **Polyglot Services**: High-performance Rust Actix-Web auth gateway paired with an asynchronous Python FastAPI RAG engine on Render
- **RESTful Endpoints**: Clean JSON and multipart endpoints documented via Swagger UI (`/docs`)

---

## 🏗️ Architecture

### System Components

```text
+-----------------------------------------------------------------+
|                         User Interface                          |
|  +-----------------------------------------------------------+  |
|  |  Streamlit Web Application (Streamlit Community Cloud)    |  |
|  |  • Sign In / Create Account & Guest Demo Entry            |  |
|  |  • Chat Interface & Starter Prompts                       |  |
|  |  • Document Upload (PDF, TXT, DOCX)                       |  |
|  +-----------------------------------------------------------+  |
+-----------------------------------------------------------------+
                 |                               |
   (Authenticated Chat & Auth)            (Guest Mode &
                 |                      Document Uploads)
                 v                               |
+---------------------------------+              |
|  Rust Auth BFF (Render)         |              |
|  • POST /api/init (x-api-token) |              |
|  • POST /api/create_user        |              |
|  • POST /api/login (JWT)        |              |
|  • POST /api/chat (JWT Proxy)   |              |
+---------------------------------+              |
        |                 |                      |
        v                 +-----------+          |
+---------------+                     |          |
| MongoDB Atlas |                     v          v
| (users col)   |       +---------------------------------+
+---------------+       |  FastAPI Backend (Render)       |
                        |  • POST /rag/query              |
                        |  • POST /rag/documents/upload   |
                        +---------------------------------+
                                         |
                                         v
+-----------------------------------------------------------------+
|                    LangGraph Orchestration                      |
|  +---------+   +----------+   +---------+   +----------+        |
|  | Query   |-->| Classify |-->| Router  |-->| Pipeline |        |
|  | Analyze |   | Query    |   | Output  |   | Exec     |        |
|  +---------+   +----------+   +---------+   +----------+        |
+-----------------------------------------------------------------+
                                 |
        +------------------------+------------------------+
        v                        v                        v
   +----------+            +-----------+           +-------------+
   | Retriever|            | General   |           | Web Search  |
   | (FAISS)  |            | LLM       |           | (Tavily)    |
   +----------+            +-----------+           +-------------+
        |                        |                        |
        +------------------------+------------------------+
                                 |
                                 v
                  +-----------------------------+
                  | Response + MongoDB History  |
                  +-----------------------------+
```

### Graph Nodes

1. **query_analysis**: Analyzes and classifies incoming queries
2. **retriever**: Retrieves relevant chunks from the FAISS vector store
3. **grade**: Evaluates relevance of retrieved documents
4. **rewrite**: Optimizes query phrasing for better retrieval results
5. **generate**: Generates final response from retrieved context
6. **web_search**: Performs real-time web search via Tavily when needed
7. **general_llm**: Provides direct general knowledge answers

---

## 📦 Project Structure

```text
adaptive_rag/
├── auth-bff/                         # Rust Actix-Web Authentication BFF
│   ├── Cargo.toml                    # Rust crate dependencies (actix-web, argon2, jsonwebtoken, mongodb)
│   ├── Cargo.lock                    # Locked dependency versions
│   └── src/
│       ├── main.rs                   # Actix-Web server, middleware scopes & dynamic $PORT binding
│       ├── auth.rs                   # Argon2id password hashing & JWT generation/validation
│       ├── middleware.rs             # x-api-token and Bearer JWT verification middleware
│       ├── models.rs                 # Request/response structs for auth and chat proxying
│       ├── state.rs                  # MongoDB Atlas users collection & shared app state
│       ├── controllers/              # Route handlers
│       │   ├── mod.rs                # Controller module exports
│       │   ├── init_controller.rs    # POST /api/init session token endpoint
│       │   ├── user_controller.rs    # POST /api/create_user & POST /api/login endpoints
│       │   └── chat_controller.rs    # POST /api/chat authenticated proxy to Python backend
│       └── services/                 # Helper services
│           ├── mod.rs                # Service module exports
│           └── chat_service.rs       # Python response parsing helpers
│
├── src/                              # Main Python FastAPI backend source code
│   ├── main.py                       # FastAPI application entry point & CORS
│   ├── api/                          # API routes and endpoints
│   │   └── routes.py                 # /rag/query and /rag/documents/upload endpoints
│   ├── config/                       # Configuration management
│   │   ├── settings.py               # OpenRouter, Tavily & MongoDB settings
│   │   └── prompts.yaml              # LLM prompts and system messages
│   ├── core/                         # Core utilities
│   │   ├── config.py                 # Core configuration
│   │   └── logger.py                 # Logging setup
│   ├── db/                           # Database layer
│   │   └── mongo_client.py           # Async MongoDB Atlas client initialization
│   ├── llms/                         # Language model integrations
│   │   └── openai.py                 # OpenRouter LLM initialization (OpenAI-compatible client)
│   ├── memory/                       # Chat memory management
│   │   ├── chat_history_mongo.py     # MongoDB-backed session chat history
│   │   └── chathistory_in_memory.py  # In-memory chat history (fallback)
│   ├── models/                       # Pydantic data models and schemas
│   │   ├── state.py                  # LangGraph state definition
│   │   ├── query_request.py          # Query request schema
│   │   ├── grade.py                  # Relevance grade model
│   │   ├── route_identifier.py       # Route classification model
│   │   └── verification_result.py    # Answer verification model
│   ├── rag/                          # RAG pipeline implementation
│   │   ├── graph_builder.py          # LangGraph workflow construction
│   │   ├── nodes.py                  # Graph node implementations
│   │   ├── retriever_setup.py        # OpenRouter embeddings & FAISS retriever setup
│   │   ├── document_upload.py        # PDF, TXT, and DOCX parsing & chunking
│   │   └── reAct_agent.py            # ReAct agent setup
│   └── tools/                        # Utility tools and functions
│       ├── common_tools.py           # Description enhancement & shared utilities
│       └── graph_tools.py            # Graph routing and decision tools
│
├── streamlit_app/                    # Streamlit web application
│   ├── home.py                       # Sign In / Create Account & Guest Mode entry point
│   ├── pages/                        # Multi-page application
│   │   └── chat.py                   # Chat interface, logout controls & multi-format upload
│   └── utils/                        # Streamlit utilities
│       └── api_client.py             # Rust BFF & Python FastAPI REST API client
│
├── README.md                         # Project overview & setup guide
├── requirements.txt                  # Python dependencies
├── CODE_STYLE_GUIDE.md               # Code formatting standards
├── DOCUMENTATION_INDEX.md            # Documentation navigation index
├── DOCUMENT_FLOW_VISUAL.md           # Visual architecture diagrams
├── DOCUMENT_UPLOAD_FLOW.md           # Document ingestion details
└── QUICK_REFERENCE.md                # Quick reference guide
```

---

## 🔌 API Endpoints

### Live & Local Base URLs

- **Python RAG Backend (Render):** `https://adaptive-rag-backend-c8m7.onrender.com`
- **Local Python Backend:** `http://localhost:8000`
- **Local Rust Auth BFF:** `http://localhost:8080`

### 1. Rust Auth BFF Endpoints (`/api`)

**Initialize Session API Token (`POST /api/init`)**

```http
POST /api/init
```

```json
{
  "api_token": "550e8400-e29b-41d4-a716-446655440000",
  "jwt": null
}
```

**Register User (`POST /api/create_user`)**

```http
POST /api/create_user
Content-Type: application/json
x-api-token: <api_token>

{
  "username": "alice",
  "password": "your_password"
}
```

**Authenticate User (`POST /api/login`)**

```http
POST /api/login
Content-Type: application/json
x-api-token: <api_token>

{
  "username": "alice",
  "password": "your_password"
}
```

```json
{
  "api_token": null,
  "jwt": "<signed_jwt_token>"
}
```

**Authenticated RAG Chat Proxy (`POST /api/chat`)**

```http
POST /api/chat
Content-Type: application/json
x-api-token: <api_token>
Authorization: Bearer <signed_jwt_token>

{
  "query": "Summarize my uploaded document"
}
```

```json
{
  "answer": "Based on the document, the main topic is..."
}
```

---

### 2. Python RAG Query Endpoint

**Process a RAG query and get an intelligent response**

```http
POST /rag/query
Content-Type: application/json

{
  "query": "What is the main topic of the document?",
  "session_id": "guest-a1b2c3d4"
}
```

**Response:**

```json
{
  "result": {
    "type": "ai",
    "content": "Based on the document, the main topic is..."
  }
}
```

**Parameters:**

- `query` (string, required): User's question or query
- `session_id` (string, required): Unique session identifier for conversation tracking

---

### 3. Document Upload Endpoint

**Upload documents for FAISS vector indexing**

```http
POST /rag/documents/upload
X-Description: Brief description of the document

Form Data:
- file: <PDF, TXT, or DOCX file>
```

**Response:**

```json
{
  "status": true
}
```

**Headers:**

- `X-Description` (string, required): Document description used by the agent router

**Supported Formats:**

- PDF (`.pdf`)
- Plain Text (`.txt`)
- Word Document (`.docx`)

---

## 📖 Usage Guide

### 1. Prerequisites

- Python 3.9 or higher
- Rust & Cargo (1.75+ for running `auth-bff` locally)
- MongoDB Atlas URI (used for both chat history and `users` authentication storage)
- OpenRouter API key (used across LLM generation, query routing, and vector embeddings)
- Tavily API key (for real-time web search)

### 2. Installation

```bash
# Clone the repository
git clone https://github.com/asbhadauria1/adaptive_rag.git
cd adaptive_rag

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install Python dependencies
pip install -r requirements.txt
```

### 3. Environment Configuration

Create a `.env` file in the project root (and export matching variables for `auth-bff`):

```env
# OpenRouter Configuration (LLM & Embeddings across settings.py, openai.py, retriever_setup.py)
OPENROUTER_API_KEY=your_openrouter_api_key_here

# Tavily Search Configuration
TAVILY_API_KEY=your_tavily_api_key_here

# MongoDB Atlas Configuration (Shared by Python RAG & Rust Auth BFF)
MONGODB_URL=your_mongodb_connection_string_here
MONGODB_DB_NAME=adaptive_rag

# Rust Auth BFF Configuration
PYTHON_BACKEND_URL=http://127.0.0.1:8000
JWT_SECRET=your_super_secret_jwt_key_here
RUST_BFF_URL=http://127.0.0.1:8080
```

### 4. Running the Application Locally

**Start Python FastAPI Backend:**

```bash
python -m uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

**Start Rust Auth BFF:**

```bash
cd auth-bff
cargo run --release
```

**Start Streamlit Frontend:**

```bash
streamlit run streamlit_app/home.py
```

**Access Locally:**

- Web Interface: `http://localhost:8501`
- Swagger API Docs: `http://localhost:8000/docs`
- Rust Auth BFF: `http://localhost:8080`

### 5. Example Usage

**Using the Web Interface:**

1. Open the live Streamlit app (or `http://localhost:8501`)
2. Create an account and sign in via the Rust Auth BFF, or click **Continue as Guest (Instant Demo)**
3. Upload a `.pdf`, `.txt`, or `.docx` file with a brief description in the sidebar
4. Click a starter prompt or ask any question in the chat input

**Using cURL:**

```bash
# Upload a document
curl -X POST https://adaptive-rag-backend-c8m7.onrender.com/rag/documents/upload \
  -H "X-Description: Sample document about Python" \
  -F "file=@document.pdf"

# Query the RAG system
curl -X POST https://adaptive-rag-backend-c8m7.onrender.com/rag/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Summarize the uploaded document",
    "session_id": "user_123"
  }'
```

---

## ☁️ Deployment

- **Python RAG Backend (Render):** Deployed as a FastAPI web service at `https://adaptive-rag-backend-c8m7.onrender.com`. Because it runs on Render's free tier (512MB RAM), the container sleeps after 15 minutes of inactivity—allow ~30 seconds for the first request to wake the server.
- **Rust Auth BFF (Render):** Deployed as a separate Rust web service (`Root Directory: auth-bff`, `Build Command: cargo build --release`, `Start Command: ./target/release/Agentic-BFF`) connected to MongoDB Atlas and the Python backend.
- **Frontend (Streamlit Community Cloud):** Runs `streamlit_app/home.py` and connects to both services via `PYTHON_BASE_URL` and `RUST_BFF_URL` in Streamlit Secrets.

---

## 📊 Performance Optimization

- **Low-Memory Cloud Architecture**: Replaced local PyTorch/HuggingFace embedding weights with OpenRouter API embeddings and lazy-loaded singletons, reducing backend RAM footprint to ~130MB
- **Compiled Rust Auth Gateway**: Zero-GC Actix-Web BFF binary (`./target/release/Agentic-BFF`) handles Argon2id hashing and JWT verification with minimal memory overhead
- **Document Chunking**: Configurable recursive splitting (`1000` chars, `150` overlap) via `RecursiveCharacterTextSplitter`
- **Fast Vector Lookup**: In-memory **FAISS** similarity search with dynamic tool descriptions
- **Async Persistence**: Non-blocking MongoDB Atlas operations via `motor` (Python) and `mongodb` async driver (Rust)

---

## 📚 Technology Stack

| Component                           | Technology                                   | Version           |
| :---------------------------------- | :------------------------------------------- | :---------------- |
| **Auth Gateway (BFF)**        | Rust + Actix-Web                             | `4.10.2`        |
| **Password & Token Security** | Argon2id + `jsonwebtoken`                  | `0.5` / `9.x` |
| **LLM Framework**             | LangChain                                    | `~0.3.27`       |
| **Workflow Orchestration**    | LangGraph                                    | `~0.5.4`        |
| **RAG Web Framework**         | FastAPI                                      | Latest            |
| **ASGI Server**               | Uvicorn                                      | Latest            |
| **UI Framework**              | Streamlit                                    | Latest            |
| **Vector Store**              | FAISS (`faiss-cpu`)                        | Latest            |
| **Embeddings**                | OpenRouter API Embeddings                    | Latest            |
| **Database (Chat & Users)**   | MongoDB Atlas (`motor` & Rust `mongodb`) | Latest            |
| **Document Loaders**          | `pypdf`, `docx2txt`, `TextLoader`      | Latest            |
| **LLM Provider**              | OpenRouter                                   | Latest            |
| **Web Search**                | Tavily                                       | Latest            |
| **Data Validation**           | Pydantic                                     | `~2.11.7`       |

---

## 📝 Documentation References

- [CODE_STYLE_GUIDE.md](CODE_STYLE_GUIDE.md) - Comprehensive coding standards
- [QUICK_REFERENCE.md](QUICK_REFERENCE.md) - Quick patterns and templates
- [DOCUMENT_FLOW_VISUAL.md](DOCUMENT_FLOW_VISUAL.md) - Visual pipeline flows
- [DOCUMENT_UPLOAD_FLOW.md](DOCUMENT_UPLOAD_FLOW.md) - Document ingestion details
- [DOCUMENTATION_INDEX.md](DOCUMENTATION_INDEX.md) - Full documentation index

---

## ❓ FAQ

**Q: Do I have to create an account to test the app?**
A: No—you can either create an account (persisted in MongoDB Atlas via the Rust Actix-Web BFF) or click **Continue as Guest (Instant Demo)** on the landing page for immediate access.

**Q: How do I upload multiple documents?**
A: Upload one document at a time through the Streamlit sidebar (`PDF`, `TXT`, or `DOCX`). Each upload indexes the new document into the active FAISS store.

**Q: Why does the first request sometimes take ~30 seconds?**
A: Both the Rust BFF and Python backend run on Render's free tier, which spins down after 15 minutes of inactivity. Once awake, subsequent queries respond within seconds.

**Q: How is conversation history and user data stored?**
A: MongoDB Atlas stores both user credentials (`users` collection via Rust) and chat messages (`session_id`-keyed history via Python) persistently across restarts.

---

## 📄 License

This project is open-source under the MIT License.

---

## 👤 Author

**Aditya Singh Bhadauria**

- GitHub: [@asbhadauria1](https://github.com/asbhadauria1)
- Project: [Adaptive RAG](https://github.com/asbhadauria1/adaptive_rag)
