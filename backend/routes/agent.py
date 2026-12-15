
from fastapi import APIRouter
from pydantic import BaseModel

from backend.agent.agent import agent

router = APIRouter()


class AgentQuestion(BaseModel):
    question: str


@router.post("/agent/ask")
def ask_agent(request: AgentQuestion):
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
