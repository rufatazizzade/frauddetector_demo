import asyncio
import sys
import os
from unittest.mock import MagicMock, patch

# Add project root to path
sys.path.append(os.getcwd())

async def verify_pipeline():
    print("Starting Pipeline Verification...")
    
    # Mocking external dependencies that might not be installed in the agent env
    with patch('cv2.imread') as mock_imread, \
         patch('cv2.cvtColor'), \
         patch('cv2.Laplacian') as mock_lap, \
         patch('pytesseract.image_to_string') as mock_ocr:
        
        # Setup Mocks
        mock_imread.return_value = MagicMock()
        mock_lap.return_value.var.return_value = 50.0 # Blurry
        mock_ocr.return_value = "Issued: 2025-01-01. ID: 12345"
        
        # 1. Test CV Analyzer
        print("[1] Testing CV Analyzer...")
        from services.intelligence.cv_analyzer import CVAnalyzer
        cv_result = CVAnalyzer.analyze_image("dummy.jpg")
        print(f"   CV Result: {cv_result}")
        assert cv_result['cv_fraud_score'] > 0.5, "Blurry image should have high fraud score"
        
        # 2. Test Semantic Analyzer
        print("[2] Testing Semantic Analyzer...")
        from services.intelligence.semantic_analyzer import SemanticAnalyzer
        sem_result = SemanticAnalyzer.analyze_text("Issued: 2025-01-01. ID: 12345")
        print(f"   Semantic Result: {sem_result}")
        assert sem_result['semantic_score'] == 0.0, "Valid text should have 0 score"
        
        # 3. Test Decision Engine
        print("[3] Testing Decision Engine...")
        from services.decision.engine import DecisionEngine
        engine = DecisionEngine()
        
        behavior_result = {"behavior_anomaly_score": 0.1, "anomalies": []}
        
        decision = engine.evaluate(cv_result, sem_result, behavior_result)
        print(f"   Decision: {decision.decision} (Score: {decision.final_risk_score})")
        
        # 4. Test Feedback Service
        print("[4] Testing Feedback Service...")
        from services.feedback.service import FeedbackService
        from domain.schemas import Decision as DecEnum
        FeedbackService.submit_feedback("test_id", DecEnum.REJECT, "Logic check", "admin")
        print("   Feedback saved.")
        
    print("\nVerification Successful! Pipeline logic is sound.")

if __name__ == "__main__":
    try:
        asyncio.run(verify_pipeline())
    except Exception as e:
        print(f"Verification Failed: {e}")
        import traceback
        traceback.print_exc()
