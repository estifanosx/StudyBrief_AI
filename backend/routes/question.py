from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Literal
from backend.rag.answer_pipline import answer_question
from backend.auth.dependencies import get_current_user
from backend.auth.model import User

router = APIRouter()


class QuestionRequest(BaseModel):
    question: str
    language: Literal["English", "Amharic", "Afaan Oromo"] = "English"


@router.post("/ask")
def ask_question(
    data: QuestionRequest,
    current_user: User = Depends(get_current_user)
):
    answer = answer_question(
    data.question,
    current_user.id,
    data.language
)

    return {
        "question": data.question,
        "answer": answer
    }