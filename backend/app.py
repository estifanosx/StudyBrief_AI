
import os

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


# Prevent showcase mode from being enabled in production.
if (
    os.getenv("RENDER")
    and os.getenv("SHOWCASE_MODE", "false").strip().lower() == "true"
):
    raise RuntimeError(
        "SHOWCASE_MODE must not be enabled on Render."
    )


@app.on_event("startup")
def startup():
    # Validate required production secrets before accepting requests.
    if os.getenv("RENDER"):
        missing = [
            name for name in ("JWT_SECRET", "OTP_SECRET")
            if not os.getenv(name, "").strip()
        ]

        if missing:
            raise RuntimeError(
                "Missing required environment variables: "
                + ", ".join(missing)
            )

    initialize_database()


def _normalize(origin: str) -> str:
    # Browser Origin headers never have a trailing slash.
    return origin.strip().rstrip("/")


# Frontend origins allowed to communicate with this API.
ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "https://studybrief-ai.vercel.app",
    "https://study-brief-ai.vercel.app",
]

# Optional extra origins on Render, comma-separated.
ALLOWED_ORIGINS += os.getenv("ALLOWED_ORIGINS", "").split(",")

ALLOWED_ORIGINS = sorted({
    _normalize(origin)
    for origin in ALLOWED_ORIGINS
    if origin.strip()
})


app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register API routers.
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
    return {"message": "welcome to StudyBrief-Ai"}
