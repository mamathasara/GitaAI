import uuid
from datetime import datetime

from fastapi import FastAPI
from pydantic import BaseModel

from app.config import settings
from app.database import get_history, save_message
from app.graph import build_graph

app = FastAPI(title=settings.app_name)
graph_app = build_graph()


class ChatRequest(BaseModel):
    question: str
    session_id: str | None = None


class ChatResponse(BaseModel):
    session_id: str
    answer: str


class ChatHistoryItem(BaseModel):
    question: str
    answer: str
    created_at: datetime


@app.get("/")
def read_root():
    return {"message": f"Welcome to {settings.app_name}", "environment": settings.app_env}


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    session_id = request.session_id or str(uuid.uuid4())
    result = graph_app.invoke({"question": request.question})
    answer = result["answer"]
    save_message(session_id, request.question, answer)
    return ChatResponse(session_id=session_id, answer=answer)


@app.get("/chat/{session_id}/history", response_model=list[ChatHistoryItem])
def chat_history(session_id: str):
    history = get_history(session_id)
    return [
        ChatHistoryItem(question=m.question, answer=m.answer, created_at=m.created_at)
        for m in history
    ]
