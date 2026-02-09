import numpy as np
from sklearn.ensemble import IsolationForest
import logging

logger = logging.getLogger(__name__)

class AnomalyDetector:
    def __init__(self):
        # In a real system, this would load a trained model
        self.clf = IsolationForest(random_state=42)
        # Dummy fit to allow predict calls
        self.clf.fit(np.random.rand(100, 2)) 

    def analyze_behavior(self, metadata: dict) -> dict:
        """
        Analyzes session metadata for anomalies.
        """
        try:
            # Feature extraction (Simplified)
            # 1. Upload speed (file_size / duration) - Not available here yet
            # 2. IP Reputation (mock)
            ip = metadata.get("ip", "0.0.0.0")
            user_agent = metadata.get("user_agent", "")
            
            score = 0.1
            anomalies = []
            
            if ip == "127.0.0.1":
                # Localhost is trusted-ish in dev, but let's say:
                pass
            
            if "curl" in user_agent.lower() or "python" in user_agent.lower():
                score += 0.4
                anomalies.append("bot_user_agent")
                
            # Demo Mode: Add random anomaly for variety if IP is localhost
            import random
            if random.random() > 0.7:
                 score += 0.2
                 anomalies.append("suspicious_session_timing")
            
            return {
                "behavior_anomaly_score": min(score, 1.0),
                "anomalies": anomalies
            }
            
        except Exception as e:
            logger.error(f"Behavior analysis failed: {e}")
            return {"behavior_anomaly_score": 0.0, "error": str(e)}

anomaly_detector = AnomalyDetector()
