
from fastapi import APIRouter
from pydantic import BaseModel
from backend.rag.answer_pipline import answer_question

router = APIRouter()

class QuestionRequest(BaseModel):
    question: str


@router.post("/ask")
def ask_question(data: QuestionRequest):

    answer = answer_question(data.question)

    return {
        "question": data.question,
        "answer": answer
    }
