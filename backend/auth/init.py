from backend.auth.database import Base, engine
from backend.auth.model import User,EmailVerification

Base.metadata.create_all(bind=engine)

print("Database tables created successfully!")