
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.auth.database import get_db
from backend.auth.dependencies import get_current_user
from backend.auth.model import User
from backend.quiz.model import Quiz
from backend.quiz.schemas import QuizSubmission
from backend.quiz.service import generate_quiz

router = APIRouter()

@router.post("/quiz/generate")
def create_quiz(
    current_user: User = Depends(get_current_user)
):
    try:
        quiz = generate_quiz(current_user.id)

        return {
            "message": "Quiz generated successfully",
            "quiz_id": quiz.id,
            "total_questions": len(quiz.questions)
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
@router.get("/quiz/{quiz_id}")
def get_quiz(
    quiz_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    
    quiz = db.query(Quiz).filter(
        Quiz.id == quiz_id,
        Quiz.user_id == current_user.id
    ).first()

    if not quiz:
        raise HTTPException(
            status_code=404,
            detail="Quiz not found"
        )


    questions = []

    for question in quiz.questions:
        questions.append({
            "question": question["question"],
            "options": question["options"]
        })

    return {
        "quiz_id": quiz.id,
        "questions": questions
    }


@router.post("/quiz/{quiz_id}/submit")
def submit_quiz(
    quiz_id: int,
    data: QuizSubmission,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
 
    quiz = db.query(Quiz).filter(
        Quiz.id == quiz_id,
        Quiz.user_id == current_user.id
    ).first()

    if not quiz:
        raise HTTPException(
            status_code=404,
            detail="Quiz not found"
        )

    
    total_questions = len(quiz.questions)

    if total_questions == 0:
        raise HTTPException(
            status_code=400,
            detail="This quiz contains no questions."
        )

    expected_ids = {
        str(index)
        for index in range(1, total_questions + 1)
    }

    if set(data.answers.keys()) != expected_ids:
        raise HTTPException(
            status_code=400,
            detail="Submit exactly one answer for every question."
        )

   
    results = []
    score = 0

    for index, question in enumerate(quiz.questions, start=1):
        question_id = str(index)

        submitted_answer = data.answers[question_id]
        correct_answer = question["correct_answer"]

        is_correct = submitted_answer == correct_answer

        if is_correct:
            score += 1

        results.append({
            "question_id": question_id,
            "submitted_answer": submitted_answer,
            "correct_answer": correct_answer,
            "is_correct": is_correct,
            "explanation": question["explanation"]
        })

 
    percentage = round(
        (score / total_questions) * 100,
        2
    )

    
    return {
        "quiz_id": quiz.id,
        "score": score,
        "total_questions": total_questions,
        "percentage": percentage,
        "results": results
    }
