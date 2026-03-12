from pydantic import BaseModel, Field
from typing import List, Optional
from bson import ObjectId
from datetime import datetime
from app.models.question import PyObjectId


class AnsweredQuestion(BaseModel):
    question_id: str
    topic: str
    difficulty: float
    is_correct: bool


class UserSessionModel(BaseModel):
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    session_id: str
    ability_score: float = 0.5          # Starts at baseline 0.5
    questions_answered: List[AnsweredQuestion] = []
    topics_struggled: List[str] = []    # Topics where user answered wrong
    status: str = "in_progress"         # "in_progress" or "completed"
    study_plan: Optional[str] = None    # AI-generated plan after test ends
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}
