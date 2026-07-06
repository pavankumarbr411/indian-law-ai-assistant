# app/routes/chat.py
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from ..ai_module.rag_agent import answer_query

router = APIRouter(prefix="/chat", tags=["Chat"])

class ChatQuery(BaseModel):
    question: str

@router.post("/", summary="Ask a question to the AI assistant")
async def chat_query(query: ChatQuery):
    user_question = query.question.strip()

    if not user_question:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Question cannot be empty"
        )

    result = answer_query(user_question)

    # 🔥 RETURN ONLY THE STRING ANSWER FOR CHAT UI
    return result["answer"]