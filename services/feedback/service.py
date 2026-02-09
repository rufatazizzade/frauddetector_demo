from datetime import datetime
import json
import os
from domain.schemas import Decision

FEEDBACK_FILE = "storage/feedback.jsonl"

class FeedbackService:
    @staticmethod
    def submit_feedback(doc_id: str, actual_decision: Decision, comments: str, reviewer_id: str):
        """
        Stores human feedback for model retraining.
        """
        feedback_entry = {
            "doc_id": doc_id,
            "actual_decision": actual_decision,
            "comments": comments,
            "reviewer_id": reviewer_id,
            "timestamp": datetime.now().isoformat()
        }
        
        # Append to JSONL file (Simulating immutable log)
        with open(FEEDBACK_FILE, "a") as f:
            f.write(json.dumps(feedback_entry) + "\n")
            
        return feedback_entry
