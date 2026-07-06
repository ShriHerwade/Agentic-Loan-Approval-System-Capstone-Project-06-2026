"""Applicant Profile Agent - analyzes applicant information."""

from typing import Any, Dict
from app.mcp.applicant_server import ApplicantMCPServer
from app.mcp.risk_server import RiskRulesMCPServer
import logging

logger = logging.getLogger(__name__)


class ApplicantProfileAgent:
    """Agent for analyzing applicant profile."""

    def __init__(self):
        """Initialize agent."""
        self.applicant_server = ApplicantMCPServer()
        self.risk_server = RiskRulesMCPServer()

    def analyze(self, loan_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze applicant profile.

        Args:
            loan_data: Loan application data

        Returns:
            Analysis results
        """
        try:
            logger.info("Starting Applicant Profile Agent analysis")

            employment_type = loan_data.get("employment_type")
            credit_score = loan_data.get("credit_score", 0)

            # Get risk factors
            risk_factors = self.risk_server.get_risk_factors(credit_score, employment_type)

            if "error" in risk_factors:
                raise Exception(f"Risk factors error: {risk_factors['error']}")

            income_stability = risk_factors.get("income_stability", 0)
            employment_risk = risk_factors.get("employment_risk", 0)
            credit_category = risk_factors.get("credit_category", "Unknown")

            # Assess completeness
            required_fields = [
                "applicant_id",
                "monthly_income",
                "employment_type",
                "credit_score",
                "loan_amount",
            ]
            completeness = sum(1 for field in required_fields if field in loan_data) / len(
                required_fields
            )
            completeness_score = completeness * 100

            result = {
                "income_stability": income_stability,
                "employment_risk": employment_risk,
                "employment_type": employment_type,
                "credit_score": credit_score,
                "credit_category": credit_category,
                "application_completeness": completeness_score,
                "reasoning": self._generate_reasoning(
                    income_stability, employment_risk, credit_category, completeness_score
                ),
            }

            logger.info(f"Applicant Profile Agent completed: {result}")
            return result

        except Exception as e:
            logger.error(f"Error in Applicant Profile Agent: {e}")
            return {"error": str(e)}

    @staticmethod
    def _generate_reasoning(
        income_stability: float, employment_risk: float, credit_category: str, completeness: float
    ) -> str:
        """Generate reasoning for analysis."""
        reasoning = f"""
Applicant Profile Analysis:
- Income Stability Score: {income_stability:.1f}/100 ({
"Very Stable" if income_stability > 80 else "Stable" if income_stability > 60 else "Moderate" if income_stability > 40 else "Unstable"})
- Employment Risk: {employment_risk:.1f}/100
- Credit Category: {credit_category}
- Application Completeness: {completeness:.1f}%

The applicant shows {"strong" if income_stability > 70 else "moderate" if income_stability > 50 else "weak"} income stability
and {"acceptable" if employment_risk < 40 else "elevated"} employment risk.
Credit profile is {credit_category.lower()}.
"""
        return reasoning.strip()

    def cleanup(self):
        """Cleanup resources."""
        self.applicant_server.close()
        self.risk_server = None
