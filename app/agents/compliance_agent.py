"""Compliance & Action Agent - handles compliance and actions."""

from typing import Any, Dict
from app.mcp.notification_server import NotificationMCPServer
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class ComplianceAgent:
    """Agent for compliance checks and actions."""

    def __init__(self):
        """Initialize agent."""
        self.notification_server = NotificationMCPServer()

    def process(self, loan_data: Dict[str, Any], decision_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process compliance and generate actions.

        Args:
            loan_data: Loan application data
            decision_data: Decision data from decision agent

        Returns:
            Compliance result and actions
        """
        try:
            logger.info("Starting Compliance & Action Agent")

            # Generate case ID
            import uuid
            case_id = f"CASE-{uuid.uuid4().hex[:12].upper()}"

            decision = decision_data.get("decision", "manual_review")
            risk_score = decision_data.get("risk_score", 0)

            # Determine actions based on decision
            actions = self._determine_actions(decision, risk_score)

            # Log the decision
            notification_result = self.notification_server.log_decision(
                loan_id=loan_data.get("id", 0),
                decision=decision,
                risk_score=risk_score,
                confidence=decision_data.get("confidence", 0),
                details="; ".join(actions),
            )

            result = {
                "case_id": case_id,
                "decision": decision,
                "timestamp": datetime.utcnow().isoformat(),
                "actions": actions,
                "audit_entry": {
                    "case_id": case_id,
                    "decision": decision,
                    "risk_score": risk_score,
                    "timestamp": datetime.utcnow().isoformat(),
                },
                "notification": {
                    "type": f"DECISION_{decision.upper()}",
                    "message": self._generate_notification(decision, risk_score),
                },
                "summary": self._generate_summary(decision, risk_score, actions),
                "reasoning": self._generate_reasoning(decision, actions),
            }

            logger.info(f"Compliance Agent completed: case_id={case_id}, decision={decision}")
            return result

        except Exception as e:
            logger.error(f"Error in Compliance Agent: {e}")
            return {"error": str(e)}

    @staticmethod
    def _determine_actions(decision: str, risk_score: float) -> list:
        """Determine required actions based on decision."""
        actions = []

        if decision == "approved":
            actions = [
                "Generate approval letter",
                "Prepare loan agreement",
                "Schedule fund disbursal",
                "Send approval notification",
                "Archive application",
            ]
        elif decision == "rejected":
            actions = [
                "Generate rejection letter",
                "Document rejection reason",
                "Send rejection notification",
                "Archive application",
            ]
        else:  # manual_review
            actions = [
                "Flag for manual review",
                "Assign to loan officer",
                "Schedule review meeting",
                "Prepare analysis document",
                "Send hold notification",
            ]

        # Add risk-based actions
        if risk_score > 70:
            actions.insert(0, "Flag for fraud review")

        return actions

    @staticmethod
    def _generate_notification(decision: str, risk_score: float) -> str:
        """Generate notification message."""
        if decision == "approved":
            return f"Your loan application has been APPROVED. Risk assessment: {risk_score:.1f}/100. You will receive further details shortly."
        elif decision == "rejected":
            return f"Your loan application has been REJECTED. Risk assessment: {risk_score:.1f}/100. Please contact us for feedback."
        else:
            return f"Your loan application is under REVIEW. Risk assessment: {risk_score:.1f}/100. We will contact you soon."

    @staticmethod
    def _generate_summary(decision: str, risk_score: float, actions: list) -> str:
        """Generate decision summary."""
        summary = f"""
COMPLIANCE SUMMARY:
- Decision: {decision.upper()}
- Risk Score: {risk_score:.2f}/100
- Actions Required: {len(actions)}
  • {chr(10).join(f"  • {a}" for a in actions)}
- Status: {'High Risk' if risk_score > 70 else 'Moderate Risk' if risk_score > 40 else 'Low Risk'}
"""
        return summary.strip()

    @staticmethod
    def _generate_reasoning(decision: str, actions: list) -> str:
        """Generate reasoning for compliance actions."""
        action_summary = "\n".join(f"  • {a}" for a in actions)

        reasoning = f"""
Compliance & Action Plan:
Decision: {decision.upper()}

Required Actions:
{action_summary}

This completes the full loan approval workflow.
All documentation will be prepared and applicant will be notified accordingly.
"""
        return reasoning.strip()

    def cleanup(self):
        """Cleanup resources."""
        self.notification_server.close()
