"""
API Routes — 4 endpoints for the adaptive GRE quiz engine.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.core.database import get_db
from app.services import session_service, ai_service

router = APIRouter(prefix="/api", tags=["Quiz"])


# ── Request body ──────────────────────────────────────────────────────────────

class SubmitAnswerRequest(BaseModel):
    session_id: str
    question_id: str
    selected_answer: str    # "A", "B", "C", or "D"


# ── Endpoints ─────────────────────────────────────────────────────────────────

@router.post("/session/start", summary="Start a new quiz session")
async def start_session():
    """
    Creates a new UserSession with ability_score = 0.5.
    Returns the session_id needed for all subsequent calls.
    """
    session = await session_service.create_session()
    return {
        "session_id": session["session_id"],
        "ability_score": session["ability_score"],
        "message": "Session started. Answer 10 questions to get your study plan!"
    }


@router.get("/next-question", summary="Get the next adaptive question")
async def next_question(session_id: str):
    """
    Returns the unanswered question whose difficulty is closest to
    the student's current ability score. Correct answer is hidden.
    """
    session = await session_service.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    if session["status"] == "completed":
        raise HTTPException(
            status_code=400,
            detail="Test complete! Call GET /api/study-plan to get your personalized plan."
        )

    question = await session_service.get_next_question(session_id)
    if not question:
        raise HTTPException(status_code=404, detail="No more questions available")

    return {
        "question_id":         question["_id"],
        "question_text":       question["question_text"],
        "options":             question["options"],
        "topic":               question["topic"],
        "difficulty":          question["difficulty"],
        "current_ability":     session["ability_score"],
        "questions_answered":  len(session["questions_answered"]),
        "questions_remaining": 10 - len(session["questions_answered"])
    }


@router.post("/submit-answer", summary="Submit an answer")
async def submit_answer(body: SubmitAnswerRequest):
    """
    Validates the answer, runs IRT ability update, tracks struggled topics.
    Returns correctness + updated ability score + test completion flag.
    """
    try:
        result = await session_service.submit_answer(
            session_id=body.session_id,
            question_id=body.question_id,
            selected_answer=body.selected_answer
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/study-plan", summary="Get AI-generated study plan")
async def get_study_plan(session_id: str):
    """
    Generates a personalized 3-step study plan using Claude AI.
    Only available after the test is complete (10 questions answered).
    Result is cached in the session — Claude is called only once.
    """
    session = await session_service.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    if session["status"] != "completed":
        remaining = 10 - len(session["questions_answered"])
        raise HTTPException(
            status_code=400,
            detail=f"Test not complete yet. Answer {remaining} more question(s) first."
        )

    # Return cached plan if already generated
    if session.get("study_plan"):
        return {
            "session_id":       session_id,
            "ability_score":    session["ability_score"],
            "topics_struggled": session["topics_struggled"],
            "study_plan":       session["study_plan"]
        }

    # Generate via Claude
    plan = await ai_service.generate_study_plan(
        ability_score=session["ability_score"],
        topics_struggled=session["topics_struggled"],
        questions_answered=session["questions_answered"]
    )

    # Cache in DB so we don't call Claude again for the same session
    db = get_db()
    await db["user_sessions"].update_one(
        {"session_id": session_id},
        {"$set": {"study_plan": plan}}
    )

    return {
        "session_id":       session_id,
        "ability_score":    session["ability_score"],
        "topics_struggled": session["topics_struggled"],
        "study_plan":       plan
    }
