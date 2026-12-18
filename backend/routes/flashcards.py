
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.auth.dependencies import get_current_user
from backend.auth.database import get_db
from backend.auth.model import User
from backend.flashcards.model import FlashcardSet
from backend.flashcards.schemas import FlashcardGenerationRequest
from backend.flashcards.service import generate_flashcards


router = APIRouter()


@router.post("/flashcards/generate", status_code=status.HTTP_201_CREATED)
def create_flashcards(
    data: FlashcardGenerationRequest,
    current_user: User = Depends(get_current_user)
):
    try:
        flashcard_set = generate_flashcards(
            user_id=current_user.id,
            filename=data.filename
        )

        return {
            "message": "Flashcards generated successfully",
            "flashcard_set_id": flashcard_set.id,
            "filename": flashcard_set.filename,
            "total_flashcards": len(flashcard_set.flashcards),
            "flashcards": flashcard_set.flashcards
        }

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )


@router.get("/flashcards/{flashcard_set_id}")
def get_flashcards(
    flashcard_set_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    flashcard_set = db.query(FlashcardSet).filter(
        FlashcardSet.id == flashcard_set_id,
        FlashcardSet.user_id == current_user.id
    ).first()

    if not flashcard_set:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Flashcard set not found"
        )

    return {
        "flashcard_set_id": flashcard_set.id,
        "filename": flashcard_set.filename,
        "total_flashcards": len(flashcard_set.flashcards),
        "created_at": flashcard_set.created_at,
        "flashcards": flashcard_set.flashcards
    }
