
from pydantic import BaseModel, Field
from typing import Literal


class QuizQuestion(BaseModel):
    question: str

    topic: str = Field(
        min_length=2,
        description="The main study topic tested by this question. Use a concise, consistent topic name."
    )

    options: dict[Literal["A", "B", "C", "D"], str]

    correct_answer: Literal["A", "B", "C", "D"]

    explanation: str


class QuizGeneration(BaseModel):
    questions: list[QuizQuestion] = Field(
        min_length=5,
        max_length=5
    )


class QuizSubmission(BaseModel):
    answers: dict[str, Literal["A", "B", "C", "D"]]
