
from backend.auth.database import Base, engine
from backend.auth.model import User, EmailVerification, PasswordReset
from backend.quiz.model import Quiz
from backend.flashcards.model import FlashcardSet

def initialize_database():
    Base.metadata.create_all(bind=engine)
    print("Database tables initialized successfully!")
