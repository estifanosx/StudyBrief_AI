
from datetime import datetime, timezone

from sqlalchemy import (
    ForeignKey,
    JSON,
    DateTime,
    Float,
    Integer,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.auth.database import Base


class QuizAttempt(Base):
    __tablename__ = "quiz_attempts"

    __table_args__ = (
        UniqueConstraint("quiz_id", name="uq_quiz_attempt_quiz_id"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    quiz_id: Mapped[int] = mapped_column(
        ForeignKey("quizzes.id"),
        nullable=False
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False
    )

    score: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    total_questions: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    percentage: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )

    results: Mapped[list] = mapped_column(
        JSON,
        nullable=False
    )

    topic_analysis: Mapped[list] = mapped_column(
        JSON,
        nullable=False
    )

    completed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )
