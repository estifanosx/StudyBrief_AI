
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.auth.init import initialize_database
from backend.auth.routes import router as auth_router

from backend.routes.upload import router as upload_document
from backend.routes.documents import router as documents_router
from backend.routes.question import router as ask_question
from backend.routes.agent import router as agent_router
from backend.routes.quiz import router as quiz_router
from backend.routes.flashcards import router as flashcards_router
from backend.routes.conversations import router as conversations_router


app = FastAPI()


@app.on_event("startup")
def startup():
    initialize_database()


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://study-brief-ai.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register API routers
app.include_router(upload_document)
app.include_router(documents_router)
app.include_router(ask_question)
app.include_router(agent_router)
app.include_router(quiz_router)
app.include_router(flashcards_router)
app.include_router(auth_router)
app.include_router(conversations_router)


@app.get("/")
def home():
    return {"message": "welcome to studyBrief-Ai"}
