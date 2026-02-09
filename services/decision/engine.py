from domain.schemas import Decision, RiskAnalysisResult

class DecisionEngine:
    def __init__(self):
        # Weights for different components
        self.weights = {
            "cv": 0.3,
            "semantic": 0.4,
            "behavior": 0.3
        }
        
    def evaluate_risk(self, cv_data: dict, ocr_text: str, semantic_data: dict, behavior_data: dict) -> dict:
        """
        Aggregates scores and makes a final decision.
        """
        flags = []
        flags.extend(cv_data.get("flags", []))
        flags.extend(semantic_data.get("flags", []))
        flags.extend(behavior_data.get("anomalies", []))
        
        cv_score = cv_data.get("cv_fraud_score", 0.0)
        sem_score = semantic_data.get("semantic_score", 0.0)
        beh_score = behavior_data.get("behavior_anomaly_score", 0.0)
        
        # FAIL-FAST LOGIC
        decision = "approve"
        final_score = 0.0
        
        # 1. Critical Flags -> Immediate Reject
        if "digital_perfection_detected" in flags:
            final_score = 0.99
            decision = "reject"
            flags.append("CRITICAL_CV_FAIL")
        elif "suspicious_keyword" in str(flags):
            final_score = 0.95
            decision = "reject"
            flags.append("CRITICAL_SEMANTIC_FAIL")
        # 2. Operational Failures -> Force Review
        elif "cv_analysis_failed" in flags:
            final_score = 0.50
            decision = "review"
            flags.append("MANUAL_REVIEW_REQUIRED")
        else:
            # Weighted Calculation
            final_score = (
                cv_score * self.weights["cv"] + 
                sem_score * self.weights["semantic"] + 
                beh_score * self.weights["behavior"]
            )
            
            if final_score >= 0.7:
                decision = "reject"
            elif final_score >= 0.4:
                decision = "review"
        
        # Override: High individual scores cannot be averaged down
        if cv_score > 0.8 or sem_score > 0.8:
            decision = "reject"
            final_score = max(final_score, 0.85)

        return {
            "decision": decision,
            "final_risk_score": round(final_score, 2),
            "flags": flags,
            "cv_fraud_score": cv_score,
            "semantic_score": sem_score,
            "behavior_anomaly_score": beh_score
        }
        
        return RiskAnalysisResult(
            cv_fraud_score=cv_score,
            semantic_score=sem_score,
            behavior_anomaly_score=beh_score,
            final_risk_score=final_score,
            decision=decision,
            flags=all_flags,
            details={
                "cv_metrics": cv_result.get("metrics", {}),
                "semantic_dates": semantic_result.get("extracted_dates", [])
            }
        )
