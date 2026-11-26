"""Transparent rule-based risk scoring model for the internship demo.

This is a weighted risk score, not a trained predictive ML model. It is designed
to be explainable; a real ML model can be trained later on historical deployments.
"""
class DeploymentRiskModel:
    WEIGHTS = {
        "code_changes": 0.20,
        "test_coverage": -0.30,
        "failed_tests": 0.25,
        "time_since_deploy": 0.10,
        "team_experience": -0.15,
        "complexity": 0.20,
    }
    THRESHOLDS = {"low": 0.30, "medium": 0.60, "high": 0.80}

    @staticmethod
    def _clamp(value, low=0.0, high=1.0):
        return max(low, min(high, float(value)))

    def predict(self, metrics):
        values = {
            "code_changes": self._clamp(metrics.get("code_changes", 10) / 100),
            "test_coverage": self._clamp(metrics.get("coverage", 80) / 100),
            "failed_tests": self._clamp(metrics.get("failed_tests", 0) / 10),
            "time_since_deploy": self._clamp(metrics.get("days_since_deploy", 7) / 30),
            "team_experience": self._clamp(metrics.get("team_experience", 5) / 10),
            "complexity": self._clamp(metrics.get("complexity", 5) / 10),
        }
        # Shift weighted result to a 0-1 range; clip negative contribution.
        raw = sum(self.WEIGHTS[key] * values[key] for key in self.WEIGHTS)
        score = self._clamp(raw + 0.35)
        if score >= self.THRESHOLDS["high"]:
            level, advice = "HIGH", "Manual review required; consider blocking deployment."
        elif score >= self.THRESHOLDS["medium"]:
            level, advice = "MEDIUM", "Deploy only with enhanced monitoring and review."
        elif score >= self.THRESHOLDS["low"]:
            level, advice = "LOW", "Proceed with the standard deployment process."
        else:
            level, advice = "VERY_LOW", "Low estimated risk; follow standard safeguards."
        return {
            "risk_score": round(score, 3),
            "risk_level": level,
            "recommendation": advice,
            "normalized_factors": values,
            "model_note": "Explainable weighted score; not trained on production data."
        }
