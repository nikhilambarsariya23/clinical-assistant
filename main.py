from fastapi import FastAPI
from pydantic import BaseModel
from app.core.agent import run_agent
from app.db.database import init_db

app = FastAPI(title="Clinical Assistant API")

# Initialize database on startup
@app.on_event("startup")
def startup():
    init_db()


class ChatRequest(BaseModel):
    message: str
    history: list = []


class ChatResponse(BaseModel):
    response: str
    tool_calls: list
    history: list


@app.get("/")
def root():
    return {
        "name": "Clinical Assistant API",
        "status": "running",
        "agent": "ready"
    }


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    result = run_agent(
        user_message=request.message,
        conversation_history=request.history
    )
    return ChatResponse(
        response=result["response"],
        tool_calls=result["tool_calls"],
        history=result["history"]
    )