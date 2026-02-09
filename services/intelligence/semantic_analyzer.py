import re
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class SemanticAnalyzer:
    @staticmethod
    def analyze_text(text: str) -> dict:
        """
        Analyzes extracted text for logical inconsistencies.
        """
        flags = []
        score = 0.0
        
        # 1. Date Format Consistency (Simple Regex)
        # Looks for patterns like DD/MM/YYYY or YYYY-MM-DD
        date_pattern = r'\b(\d{2}[-/]\d{2}[-/]\d{4}|\d{4}[-/]\d{2}[-/]\d{2})\b'
        dates = re.findall(date_pattern, text)
        
        # Logical check: Future dates
        current_year = datetime.now().year
        for date_str in dates:
            # Simple check for the year in the string
            # This is robust enough for the demo formats (YYYY or /YYYY)
            for year in range(current_year + 1, current_year + 10):
                if str(year) in date_str:
                    flags.append(f"future_date_{year}")
                    score += 0.4
                    break
        
        # 2. Keyword blacklist
        suspicious_keywords = ["sample", "specimen", "void"]
        for keyword in suspicious_keywords:
            if keyword.lower() in text.lower():
                flags.append(f"suspicious_keyword_{keyword}")
                score += 0.5
                
        return {
            "semantic_score": min(score, 1.0),
            "flags": flags,
            "extracted_dates": dates
        }
