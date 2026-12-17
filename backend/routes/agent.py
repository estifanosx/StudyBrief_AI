
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Literal

from backend.agent.agent import create_study_agent
from backend.auth.dependencies import get_current_user
from backend.auth.model import User

router = APIRouter()


class AgentQuestion(BaseModel):
    question: str
    language: Literal["English", "Amharic", "Afaan Oromo"] = "English"


@router.post("/agent/ask")
def ask_agent(
    request: AgentQuestion,
    current_user: User = Depends(get_current_user)
):
    agent = create_study_agent(
        current_user.id,
        request.language
    )

    response = agent.invoke({
        "messages": [
            {
                "role": "user",
                "content": request.question
            }
        ]
    })

    answer = response["messages"][-1].content

    return {"answer": answer}
