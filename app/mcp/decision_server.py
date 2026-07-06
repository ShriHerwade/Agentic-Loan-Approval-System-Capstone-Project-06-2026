"""MCP server for decision synthesis."""

from typing import Any, Dict, Tuple
from app.services.business_rules import BusinessRulesEngine
import logging

logger = logging.getLogger(__name__)


class DecisionSynthesisMCPServer:
    """MCP server for loan decision synthesis."""

    def combine_agent_scores(self, agent_results: Dict[str, Any]) -> Dict[str, Any]:
        """Combine scores from different agents.

        Args:
            agent_results: Results from all agents

        Returns:
            Combined decision factors
        """
        try:
            applicant_profile = agent_results.get("applicant_profile", {})
            financial_risk = agent_results.get("financial_risk", {})

            decision_factors = {
                "income_stability_score": applicant_profile.get("income_stability", 0),
                "employment_risk_score": applicant_profile.get("employment_risk", 0),
                "credit_risk_score": financial_risk.get("credit_risk", 0),
                "dti_risk_score": financial_risk.get("dti_risk", 0),
                "fraud_risk_score": financial_risk.get("fraud_risk", 0),
            }

            return decision_factors

        except Exception as e:
            logger.error(f"Error combining scores: {e}")
            return {"error": str(e)}

    def apply_business_rules(self, applicant_data: Dict[str, Any]) -> Dict[str, Any]:
        """Apply business rules to get decision.

        Args:
            applicant_data: Applicant information

        Returns:
            Decision and factors
        """
        try:
            decision_factors = BusinessRulesEngine.get_decision_factors(applicant_data)

            return {
                "risk_score": decision_factors.get("risk_score"),
                "confidence": decision_factors.get("confidence"),
                "decision": decision_factors.get("decision"),
                "factors": decision_factors,
            }

        except Exception as e:
            logger.error(f"Error applying business rules: {e}")
            return {"error": str(e)}

    def generate_recommendation(self, decision_factors: Dict[str, Any]) -> Dict[str, str]:
        """Generate recommendation based on decision factors.

        Args:
            decision_factors: Factors from business rules

        Returns:
            Recommendation message
        """
        try:
            decision = decision_factors.get("decision", "unknown")
            risk_score = decision_factors.get("risk_score", 0)
            confidence = decision_factors.get("confidence", 0)

            if decision == "approved":
                recommendation = (
                    f"Application APPROVED with {confidence:.1f}% confidence. "
                    f"Risk score: {risk_score:.1f}/100. "
                    "Proceed with documentation and fund disbursal."
                )
            elif decision == "rejected":
                recommendation = (
                    f"Application REJECTED with {confidence:.1f}% confidence. "
                    f"Risk score: {risk_score:.1f}/100. "
                    "Applicant does not meet minimum approval criteria."
                )
            else:  # manual_review
                recommendation = (
                    f"Application flagged for MANUAL REVIEW with {confidence:.1f}% confidence. "
                    f"Risk score: {risk_score:.1f}/100. "
                    "Human review recommended for final decision."
                )

            return {
                "recommendation": recommendation,
                "decision": decision,
                "risk_score": risk_score,
                "confidence": confidence,
            }

        except Exception as e:
            logger.error(f"Error generating recommendation: {e}")
            return {"error": str(e)}

    def finalize_decision(self, applicant_data: Dict[str, Any]) -> Dict[str, Any]:
        """Finalize loan decision.

        Args:
            applicant_data: Complete applicant data

        Returns:
            Final decision with all details
        """
        try:
            decision_factors = BusinessRulesEngine.get_decision_factors(applicant_data)

            return {
                "loan_id": applicant_data.get("loan_id"),
                "decision": decision_factors.get("decision"),
                "risk_score": decision_factors.get("risk_score"),
                "confidence": decision_factors.get("confidence"),
                "applicant_profile_score": decision_factors.get("credit_score", {}).get(
                    "risk"
                ),
                "financial_risk_score": decision_factors.get("debt_to_income", {}).get("risk"),
                "decision_factors": decision_factors,
            }

        except Exception as e:
            logger.error(f"Error finalizing decision: {e}")
            return {"error": str(e)}
