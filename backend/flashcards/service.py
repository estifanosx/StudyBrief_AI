
from backend.agent.model import llm
from backend.flashcards.schemas import FlashcardGeneration
from backend.flashcards.model import FlashcardSet
from backend.auth.database import SessionLocal
from backend.rag.vector_db import collection


def generate_flashcards(user_id: int, filename: str):

    # Retrieve every chunk belonging to this user's selected PDF.
    results = collection.get(
        where={
            "$and": [
                {"user_id": user_id},
                {"filename": filename}
            ]
        },
        include=["documents", "metadatas"]
    )

    documents = results.get("documents") or []

    if not documents:
        raise ValueError(
            "No study material found for this document."
        )

    # Combine document chunks with a maximum context size of 60,000 characters.
    MAX_CONTEXT_CHARS = 60_000
    context = "\n\n".join(documents)[:MAX_CONTEXT_CHARS]

    # Ask the LLM to return validated flashcard data.
    structured_llm = llm.with_structured_output(
        FlashcardGeneration
    )

    generated = structured_llm.invoke(
        f"""
        You are an educational flashcard generator.

        Generate exactly 10 useful flashcards using ONLY
        the study material provided below.

        Requirements:
        - Each card must contain one clear question.
        - Each card must contain an accurate answer.
        - Include a concise topic for every card.
        - Test understanding, not only memorization.
        - Avoid duplicate questions.
        - Answers should be clear and concise.
        - Do not introduce information outside the material.
        - Cover different important concepts in the document.

        STUDY MATERIAL:

        {context}
        """
    )

    db = SessionLocal()

    try:
        saved_set = FlashcardSet(
            user_id=user_id,
            filename=filename,
            flashcards=[
                card.model_dump()
                for card in generated.flashcards
            ]
        )

        db.add(saved_set)
        db.commit()
        db.refresh(saved_set)

        print(
            f"Flashcard set saved successfully. "
            f"ID: {saved_set.id}"
        )

        return saved_set

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()
