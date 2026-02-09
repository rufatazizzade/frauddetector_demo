from core.config import settings

# If Celery is not used, we don't decorate with @celery_app.task
# But we need a way to run it.
# We will define the function logic separately and wrap it if needed.

import logging
from services.intelligence.cv_analyzer import CVAnalyzer
from services.intelligence.ocr_engine import OCREngine
from services.intelligence.semantic_analyzer import SemanticAnalyzer
from services.repository import DocumentRepository
from domain.schemas import DocumentStatus, Decision
from services.decision.engine import DecisionEngine
from services.behavior.anomaly_detector import AnomalyDetector

logger = logging.getLogger(__name__)

def process_document_logic(doc_id: str, file_path: str):
    logger.info(f"Processing document {doc_id}")
    
    try:
        # Retrieve metadata for behavioral analysis
        doc_data = DocumentRepository.get(doc_id)
        if not doc_data:
            logger.error(f"Document data not found for {doc_id}")
            return

        DocumentRepository.update_status(doc_id, DocumentStatus.PROCESSING)
        
        # 1. Computer Vision Analysis
        cv_result = CVAnalyzer.analyze_image(file_path)
        
        # 2. OCR and Semantic Analysis
        extracted_text = OCREngine.extract_text(file_path)
        semantic_result = SemanticAnalyzer.analyze_text(extracted_text)
        
        # 3. Behavior Analysis
        behavior_metadata = doc_data.get("behavior", {})
        behavior_result = AnomalyDetector().analyze_behavior(behavior_metadata)
        
        # 4. Final Decision
        engine = DecisionEngine()
        risk_analysis = engine.evaluate_risk(cv_result, extracted_text, semantic_result, behavior_result)
        
        DocumentRepository.update_status(
            doc_id, 
            DocumentStatus.COMPLETED, 
            risk_analysis # Already a dict
        )
        logger.info(f"Document {doc_id} processed. Decision: {risk_analysis['decision']}")
        
    except Exception as e:
        logger.error(f"Error processing document {doc_id}: {e}")
        DocumentRepository.update_status(doc_id, DocumentStatus.FAILED)

if settings.USE_CELERY:
    from workers.celery_app import celery_app
    @celery_app.task(name="process_document")
    def process_document(doc_id: str, file_path: str):
        process_document_logic(doc_id, file_path)
else:
    # Just alias it for direct import, user will use BackgroundTasks to call it
    process_document = process_document_logic
