import json
import os
from typing import Optional, Dict
from domain.schemas import DocumentResponse, DocumentStatus

STORAGE_DIR = "storage/metadata"
os.makedirs(STORAGE_DIR, exist_ok=True)

class DocumentRepository:
    
    @staticmethod
    def save(doc: dict):
        file_path = f"{STORAGE_DIR}/{doc['id']}.json"
        
        # Convert datetime to string for JSON serialization
        doc_copy = doc.copy()
        if 'upload_time' in doc_copy and not isinstance(doc_copy['upload_time'], str):
            doc_copy['upload_time'] = doc_copy['upload_time'].isoformat()
            
        with open(file_path, "w") as f:
            json.dump(doc_copy, f, indent=2)

    @staticmethod
    def get(doc_id: str) -> Optional[dict]:
        file_path = f"{STORAGE_DIR}/{doc_id}.json"
        if not os.path.exists(file_path):
            return None
            
        with open(file_path, "r") as f:
            return json.load(f)

    @staticmethod
    def update_status(doc_id: str, status: DocumentStatus, result: dict = None):
        doc = DocumentRepository.get(doc_id)
        if doc:
            doc['status'] = status
            if result:
                doc['risk_analysis'] = result
            DocumentRepository.save(doc)
