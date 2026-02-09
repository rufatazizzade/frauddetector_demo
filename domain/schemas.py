from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum
from datetime import datetime
from uuid import UUID

class DocumentStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class Decision(str, Enum):
    APPROVE = "approve"
    REVIEW = "review"
    REJECT = "reject"

class DocumentUploadResponse(BaseModel):
    document_id: str
    status: DocumentStatus
    message: str

class RiskAnalysisResult(BaseModel):
    cv_fraud_score: float
    semantic_score: float
    behavior_anomaly_score: float
    final_risk_score: float
    decision: Decision
    flags: List[str] = []
    details: Dict[str, Any] = {}

class DocumentResponse(BaseModel):
    id: UUID
    filename: str
    status: DocumentStatus
    upload_time: datetime
    risk_analysis: Optional[RiskAnalysisResult] = None
