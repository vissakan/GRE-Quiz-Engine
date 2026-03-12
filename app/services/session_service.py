"""
Session Service — all database operations for user sessions and question selection.
"""

import uuid
from bson import ObjectId
from datetime import datetime
from app.core.database import get_db
from app.services.adaptive import update_ability, is_test_complete


async def create_session() -> dict:
    """Create a new user session with default ability score 0.5."""
    db = get_db()
    session = {
        "session_id": str(uuid.uuid4()),
        "ability_score": 0.5,
        "questions_answered": [],
        "topics_struggled": [],
        "status": "in_progress",
        "study_plan": None,
        "created_at": datetime.utcnow()
    }
    result = await db["user_sessions"].insert_one(session)
    session["_id"] = str(result.inserted_id)
    return session


async def get_session(session_id: str) -> dict | None:
    """Fetch session document by session_id."""
    db = get_db()
    return await db["user_sessions"].find_one({"session_id": session_id})


async def get_next_question(session_id: str) -> dict | None:
    """
    Pick the unanswered question whose difficulty is closest
    to the student's current ability score.
    Uses MongoDB aggregation for efficient nearest-match lookup.
    """
    db = get_db()
    session = await get_session(session_id)
    if not session:
        return None

    ability = session["ability_score"]
    answered_ids = [ObjectId(q["question_id"]) for q in session["questions_answered"]]

    pipeline = [
        {"$match": {"_id": {"$nin": answered_ids}}},
        {"$addFields": {
            "diff_from_ability": {"$abs": {"$subtract": ["$difficulty", ability]}}
        }},
        {"$sort": {"diff_from_ability": 1}},
        {"$limit": 1}
    ]

    results = await db["questions"].aggregate(pipeline).to_list(length=1)
    if not results:
        return None

    q = results[0]
    q["_id"] = str(q["_id"])
    return q


async def submit_answer(session_id: str, question_id: str, selected_answer: str) -> dict:
    """
    - Validate the answer against correct_answer in DB
    - Run IRT update to compute new ability score
    - Track topics where student struggled
    - Mark session as completed after MAX_QUESTIONS
    """
    db = get_db()
    session = await get_session(session_id)

    if not session:
        raise ValueError("Session not found")
    if session["status"] == "completed":
        raise ValueError("Test is already complete. Call /study-plan to get your results.")

    question = await db["questions"].find_one({"_id": ObjectId(question_id)})
    if not question:
        raise ValueError("Question not found")

    is_correct = selected_answer.upper() == question["correct_answer"].upper()

    new_ability = update_ability(
        current_ability=session["ability_score"],
        difficulty=question["difficulty"],
        discrimination=question["discrimination"],
        is_correct=is_correct
    )

    answered_entry = {
        "question_id": question_id,
        "topic": question["topic"],
        "difficulty": question["difficulty"],
        "is_correct": is_correct
    }

    # Track topics the student got wrong
    struggled = list(session["topics_struggled"])
    if not is_correct and question["topic"] not in struggled:
        struggled.append(question["topic"])

    new_count = len(session["questions_answered"]) + 1
    new_status = "completed" if is_test_complete(new_count) else "in_progress"

    await db["user_sessions"].update_one(
        {"session_id": session_id},
        {
            "$set": {
                "ability_score": new_ability,
                "topics_struggled": struggled,
                "status": new_status
            },
            "$push": {"questions_answered": answered_entry}
        }
    )

    return {
        "is_correct": is_correct,
        "correct_answer": question["correct_answer"],
        "new_ability_score": new_ability,
        "questions_answered": new_count,
        "test_complete": new_status == "completed"
    }
