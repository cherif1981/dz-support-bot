"""FastAPI application entry point."""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from pydantic import BaseModel, Field, field_validator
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

    @field_validator("message")
    @classmethod
    def message_must_not_be_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("message must not be blank")
        return value

class ChatResponse(BaseModel):
    reply: str
    handed_off: bool
    reason: str | None = None
    matched_faq: str | None = None
    intent: str | None = None
    confidence: float
    sentiment: str

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/chat")
def chat(request: ChatRequest) -> ChatResponse:
    return ChatResponse.model_validate(answer_message(request.message, request.customer_id))
