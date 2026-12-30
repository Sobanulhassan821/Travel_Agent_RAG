
import time

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.rag_pipeline import RAGPipeline


app = FastAPI(
    title="Travel Knowledge Assistant API"
)


# Allow the frontend to communicate with the backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Local development
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Initialize the RAG pipeline once
pipeline = RAGPipeline()


# Track session activity in RAM
sessions_last_active = {}

SESSION_TIMEOUT = 30 * 60  # 30 minutes


class ChatRequest(BaseModel):

    question: str = Field(min_length=1, max_length=4000)

    session_id: str = Field(min_length=1, max_length=100)


def cleanup_expired_sessions():

    current_time = time.monotonic()

    expired_sessions = [
        session_id
        for session_id, last_active in sessions_last_active.items()
        if current_time - last_active > SESSION_TIMEOUT
    ]

    for session_id in expired_sessions:

        pipeline.clear_session(session_id)

        sessions_last_active.pop(session_id, None)


@app.get("/")
def home():

    return {
        "message": "Travel Knowledge Assistant API is running!"
    }


@app.post("/chat")
def chat(request: ChatRequest):

    cleanup_expired_sessions()

    question = request.question.strip()

    if not question:
        return {
            "answer": "Please enter a question.",
            "sources": []
        }

    result = pipeline.ask_question(
        question=question,
        session_id=request.session_id
    )

    sessions_last_active[request.session_id] = time.monotonic()

    return result


@app.delete("/chat/{session_id}")
def clear_chat(session_id: str):

    pipeline.clear_session(session_id)

    sessions_last_active.pop(session_id, None)

    return {
        "message": "Chat history cleared successfully."
    }
