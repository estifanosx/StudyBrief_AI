
import logging
from datetime import datetime, timezone
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.agent.agent import create_study_agent
from backend.auth.dependencies import get_current_user
from backend.auth.database import get_db
from backend.auth.model import User
from backend.conversations.model import Conversation, ChatMessage

router = APIRouter()


class AgentQuestion(BaseModel):
    question: str
    language: Literal["English", "Amharic", "Afaan Oromo"] = "English"
    conversation_id: int | None = None


@router.post("/agent/ask")
def ask_agent(
    request: AgentQuestion,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    if request.conversation_id is None:
        conversation = Conversation(
            user_id=current_user.id,
            title=request.question[:200]
        )

        db.add(conversation)
        db.commit()
        db.refresh(conversation)

    else:
        conversation = db.query(Conversation).filter(
            Conversation.id == request.conversation_id,
            Conversation.user_id == current_user.id
        ).first()

        if conversation is None:
            raise HTTPException(
                status_code=404,
                detail="Conversation not found"
            )

    previous_messages = db.query(ChatMessage).filter(
        ChatMessage.conversation_id == conversation.id
    ).order_by(
        ChatMessage.created_at.desc(),
        ChatMessage.id.desc()
    ).limit(20).all()

    previous_messages.reverse()

    now = datetime.now(timezone.utc)

    user_message = ChatMessage(
        conversation_id=conversation.id,
        role="user",
        content=request.question,
        created_at=now
    )

    db.add(user_message)
    conversation.updated_at = now
    db.commit()

    messages = [
        {
            "role": message.role,
            "content": message.content
        }
        for message in previous_messages
    ]

    messages.append({
        "role": "user",
        "content": request.question
    })

    agent = create_study_agent(
        current_user.id,
        request.language
    )

    # Handle AI service failures without exposing internal errors.
    try:
        response = agent.invoke({
            "messages": messages
        })
    except Exception:
        logging.getLogger(__name__).exception(
            "Agent invocation failed"
        )
        raise HTTPException(
            status_code=502,
            detail="The AI service is unavailable. Please try again."
        )

    answer = response["messages"][-1].content

    # Save the AI response.
    assistant_now = datetime.now(timezone.utc)

    assistant_message = ChatMessage(
        conversation_id=conversation.id,
        role="assistant",
        content=answer,
        created_at=assistant_now
    )

    db.add(assistant_message)
    conversation.updated_at = assistant_now
    db.commit()

    return {
        "answer": answer,
        "conversation_id": conversation.id
    }
