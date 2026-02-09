from fastapi import APIRouter
from api.v1.endpoints import documents, feedback

api_router = APIRouter()
api_router.include_router(documents.router, prefix="/documents", tags=["documents"])
api_router.include_router(feedback.router, prefix="/admin", tags=["admin"])
