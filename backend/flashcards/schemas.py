from pydantic import BaseModel, Field


class FlashcardItem(BaseModel):
    question: str = Field(
        min_length=3,
        description="A clear question or concept prompt."
    )

    answer: str = Field(
        min_length=1,
        description="A concise and accurate answer."
    )

    topic: str = Field(
        min_length=2,
        description="The study topic of this flashcard."
    )


class FlashcardGeneration(BaseModel):
    flashcards: list[FlashcardItem] = Field(
        min_length=10,
        max_length=10
    )


class FlashcardGenerationRequest(BaseModel):
    filename: str = Field(min_length=1)