from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks, Request
from typing import List
import uuid
import shutil
import os
from datetime import datetime
from domain.schemas import DocumentUploadResponse, DocumentResponse, DocumentStatus
from core.config import settings

router = APIRouter()

# Mock database
documents_db = {}

@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    request: Request,
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...)
):
    from services.security.validator import FileValidator
    from services.security.sanitizer import FileSanitizer
    from services.repository import DocumentRepository
    from workers.tasks import process_document

    # 1. Validation
    mime_type = await FileValidator.validate_file(file)
    file_hash = await FileValidator.calculate_hash(file)
    
    # 2. Check for Duplicates (Mock DB check)
    # in real app: if db.exists(file_hash): return "Already exists"
    
    # 3. Sanitization (Read content for processing)
    content = await file.read()
    if mime_type.startswith("image/"):
        content = FileSanitizer.sanitize_image(content)
        
    doc_id = str(uuid.uuid4())
    file_location = f"storage/{doc_id}_{file.filename}"
    
    os.makedirs("storage", exist_ok=True)
    with open(file_location, "wb+") as file_object:
        file_object.write(content)
    
    doc_metadata = {
        "id": doc_id,
        "filename": file.filename,
        "status": DocumentStatus.PENDING,
        "upload_time": datetime.now(),
        "hash": file_hash,
        "path": file_location,
        "behavior": {
            "ip": request.client.host,
            "user_agent": request.headers.get("user-agent", "unknown")
        }
    }
    
    DocumentRepository.save(doc_metadata)
    
    from core.config import settings
    if settings.USE_CELERY:
        process_document.delay(doc_id, file_location)
    else:
        background_tasks.add_task(process_document, doc_id, file_location)

    return DocumentUploadResponse(
        document_id=doc_id,
        status=DocumentStatus.PENDING,
        message="Document uploaded successfully. Analysis started."
    )

@router.get("/{doc_id}", response_model=DocumentResponse)
def get_document_status(doc_id: str):
    from services.repository import DocumentRepository
    doc = DocumentRepository.get(doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc
