import cv2
import numpy as np
import logging

logger = logging.getLogger(__name__)

class CVAnalyzer:
    @staticmethod
    def analyze_image(image_path: str) -> dict:
        """
        Analyzes image for blur, noise, and manipulation artifacts.
        """
        try:
            # Read image
            img = cv2.imread(image_path)
            if img is None:
                raise ValueError("Could not read image")
            
            # Convert to grayscale
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # 1. Blur Detection (Laplacian Variance)
            blur_score = cv2.Laplacian(gray, cv2.CV_64F).var()
            logger.info(f"CV Analysis - Blur Score: {blur_score}")
            
            # Continuous scoring: Lower variance = Blurry = Higher Fraud Score
            normalized_blur = min(blur_score, 500.0) / 500.0
            cv_fraud_score = 1.0 - normalized_blur
            
            # Simple noise metric
            noise_score = np.std(gray)
            
            flags = []
            if blur_score < 100.0:
                flags.append("blur_detected")
            
            # 2. Digital Perfection / High Quality Fake Check
            # Scanned documents usually have some noise (std > 2.0). 
            # Purely digital exports often have very low noise (std < 1.0 or 2.0).
            # If the image is very sharp (blur > 200) AND has almost no noise, 
            # it might be a direct digital edit/template.
            if blur_score > 200.0 and noise_score < 5.0:
                 cv_fraud_score += 0.5
                 flags.append("digital_perfection_detected")
                 
            # Cap score
            cv_fraud_score = min(cv_fraud_score, 1.0)
            
            return {
                "cv_fraud_score": round(cv_fraud_score, 2),
                "metrics": {
                    "blur_variance": float(blur_score),
                    "noise_std": float(noise_score)
                },
                "flags": flags
            }
            
        except Exception as e:
            logger.error(f"CV Analysis failed: {e}")
            # Fail-Safe: If we can't verify it, flag it for review.
            return {
                "cv_fraud_score": 0.0, 
                "error": str(e), 
                "metrics": {"blur_variance": 0.0, "noise_std": 0.0},
                "flags": ["cv_analysis_failed"]
            }
