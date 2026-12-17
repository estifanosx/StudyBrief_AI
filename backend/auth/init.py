
from backend.auth.database import Base, engine
from backend.auth.model import User, EmailVerification
from backend.quiz.model import Quiz

Base.metadata.create_all(bind=engine)

print("Database tables created successfully!")
