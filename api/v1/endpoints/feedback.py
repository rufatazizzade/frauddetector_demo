from fastapi import APIRouter, HTTPException, Body
from pydantic import BaseModel
from domain.schemas import Decision
from services.feedback.service import FeedbackService

router = APIRouter()

class FeedbackRequest(BaseModel):
    actual_decision: Decision
    comments: str
    reviewer_id: str

@router.post("/{doc_id}/feedback")
def submit_feedback(doc_id: str, feedback: FeedbackRequest):
    try:
        FeedbackService.submit_feedback(
            doc_id, 
            feedback.actual_decision, 
            feedback.comments, 
            feedback.reviewer_id
        )
        return {"status": "success", "message": "Feedback recorded"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
