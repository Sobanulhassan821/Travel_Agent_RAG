# AI — Travel Knowledge Assistant 🇵🇰

**NICO** is a full-stack Retrieval-Augmented Generation (RAG) travel assistant designed to help users explore destinations, hidden gems, and local travel information across Pakistan (such as Hunza, Naran, and Islamabad) grounded strictly in curated travel documents.

## ✨ Features
- **Document Ingestion Pipeline:** Supports multi-format travel guides (`.pdf`, `.txt`, `.docx`) using `PyMuPDFLoader`, `TextLoader`, and `Docx2txtLoader`.
- **Custom Modular RAG Architecture:** Dedicated pipeline stages for document loading, text chunking, vector embeddings, semantic retrieval, and LLM response generation.
- **Verifiable Source Citations:** Displays exact source document references alongside every AI-generated answer to prevent hallucinations.
- **Interactive Web Interface:** Clean, responsive frontend connected to a FastAPI backend.

## 🛠️ Tech Stack
- **Backend:** Python, FastAPI, Uvicorn
- **AI / RAG Orchestration:** LangChain Community, Custom Vector Store & Retriever
- **Frontend:** HTML, CSS, JavaScript
- **Dependency Management:** `uv` (`pyproject.toml` / `requirements.txt`)

## 📂 Project Structure
```text
Travel_bot_NICO/
├── backend/
│   ├── api.py              # FastAPI endpoints
│   ├── document_loader.py  # Multi-format file loader (PDF, TXT, DOCX)
│   ├── chunking.py         # Text splitting & chunking logic
│   ├── embeddings.py       # Embedding model integration
│   ├── vector_store.py     # Vector database indexing & storage
│   ├── retriever.py        # Context retrieval logic
│   ├── llm.py              # LLM configuration & prompt handling
│   └── rag_pipeline.py     # End-to-end RAG orchestration
├── data/                   # Travel knowledge base documents
├── frontend/               # Web UI (index.html)
└── main.py                 # Application entry point
```

## 🚀 Local Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com
   cd Travel_bot_NICO
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables:**
   Create a `.env` file in the root directory and add your API keys:
   ```env
   OPENAI_API_KEY=your_api_key_here
   ```

4. **Start the backend server:**
   ```bash
   uvicorn backend.api:app --reload
   ```

5. **Launch the frontend:**
   Open `frontend/index.html` in your browser to start chatting with NICO.
