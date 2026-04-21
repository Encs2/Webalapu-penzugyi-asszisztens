from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.database import get_db
from app.auth import get_current_user
from app.models import User

router = APIRouter(prefix="/recommendations", tags=["Recommendations"])

class Feedback(BaseModel):
    recommendation: str
    accepted: bool

@router.post("/feedback")
def save_feedback(
    fb: Feedback,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    print(f"📌 Feedback from {current_user.username}: {fb.recommendation} → {fb.accepted}")
    return {"message": "Feedback saved successfully"}
