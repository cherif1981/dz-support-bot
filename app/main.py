"""FastAPI application entry point."""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from pydantic import BaseModel, Field
from app.chatbot import answer_message
from app.database import init_db

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(
    title="DZ Support Bot",
    description="Customer support in Algerian Darija, Arabic and French.",
    version="0.1.0",
    lifespan=lifespan,
)

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    customer_id: str = Field(default="anonymous", max_length=128)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/chat")
def chat(request: ChatRequest):
    return answer_message(request.message, request.customer_id)
