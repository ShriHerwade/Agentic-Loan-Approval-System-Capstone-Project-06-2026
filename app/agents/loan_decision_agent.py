"""Loan Decision Agent - makes loan decisions."""

from typing import Any, Dict
from app.mcp.decision_server import DecisionSynthesisMCPServer
import logging

logger = logging.getLogger(__name__)


class LoanDecisionAgent:
    """Agent for making loan decisions."""

    def __init__(self):
        """Initialize agent."""
        self.decision_server = DecisionSynthesisMCPServer()

    def decide(self, loan_data: Dict[str, Any], agent_results: Dict[str, Any]) -> Dict[str, Any]:
        """Make loan decision based on agent results.

        Args:
            loan_data: Loan application data
            agent_results: Results from previous agents

        Returns:
            Decision and factors
        """
        try:
            logger.info("Starting Loan Decision Agent")

            # Combine with complete applicant data
            complete_data = {**loan_data, **agent_results}

            # Apply business rules
            decision_result = self.decision_server.apply_business_rules(complete_data)

            if "error" in decision_result:
                raise Exception(f"Decision error: {decision_result['error']}")

            decision = decision_result.get("decision", "manual_review")
            risk_score = decision_result.get("risk_score", 50)
            confidence = decision_result.get("confidence", 50)
            factors = decision_result.get("factors", {})

            # Generate recommendation
            recommendation = self.decision_server.generate_recommendation(decision_result)

            result = {
                "decision": decision,
                "risk_score": risk_score,
                "confidence": confidence,
                "decision_factors": factors,
                "recommendation": recommendation.get("recommendation", ""),
                "reasoning": self._generate_reasoning(decision, risk_score, confidence),
            }

            logger.info(f"Loan Decision Agent completed: decision={decision}, risk_score={risk_score}")
            return result

        except Exception as e:
            logger.error(f"Error in Loan Decision Agent: {e}")
            return {"error": str(e)}

    @staticmethod
    def _generate_reasoning(decision: str, risk_score: float, confidence: float) -> str:
        """Generate reasoning for decision."""
        decision_emoji = "✅" if decision == "approved" else "❌" if decision == "rejected" else "⚠️"

        reasoning = f"""
Loan Decision:
{decision_emoji} Decision: {decision.upper()}
- Risk Score: {risk_score:.2f}/100
- Confidence: {confidence:.2f}%

The aggregated analysis from all agents resulted in a {decision} recommendation.
Risk score of {risk_score:.2f} indicates {"low", "moderate", "high", "critical"}[int(risk_score / 25)] risk profile.
Decision confidence is {"very high" if confidence > 85 else "high" if confidence > 70 else "moderate" if confidence > 50 else "low"}.
"""
        return reasoning.strip()

    def cleanup(self):
        """Cleanup resources."""
        self.decision_server = None
