
from backend.agent.model import llm
from backend.quiz.schemas import QuizGeneration
from backend.quiz.model import Quiz
from backend.auth.database import SessionLocal
from backend.rag.retriver import retrieve_chunks


def generate_quiz(user_id: int):

    chunks = retrieve_chunks(
        "Generate a comprehensive quiz covering the main concepts in my uploaded documents.",
        user_id
    )

    if not chunks:
        raise ValueError("No relevant study material found.")

    context = "\n\n".join(chunks)

    structured_llm = llm.with_structured_output(QuizGeneration)

    quiz = structured_llm.invoke(
        f"""
        You are an educational quiz generator.

        Generate exactly five multiple-choice questions
        using ONLY the study material below.

        Requirements:
        - Four options per question: A, B, C, D.
        - Only one correct answer per question.
        - Include a clear explanation.
        - Avoid duplicate questions.
        - Test understanding, not just memorization.
        - Do not introduce facts outside the study material.

        Topic classification requirements:
        - Assign every question one clear topic based on the study material.
        - Use concise topic names, such as "Database Fundamentals",
          "SQL", "RAG Architecture", or "Vector Databases".
        - Reuse the same topic name for questions testing the same subject.
        - Do not create a different topic for every question.
        - Include the topic field in every generated question.

        STUDY MATERIAL:
        {context}
        """
    )

    db = SessionLocal()

    try:
        saved_quiz = Quiz(
            user_id=user_id,
            questions=[
                question.model_dump()
                for question in quiz.questions
            ]
        )

        db.add(saved_quiz)
        db.commit()
        db.refresh(saved_quiz)

        print(f"Quiz saved successfully. Quiz ID: {saved_quiz.id}")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()

    return saved_quiz
