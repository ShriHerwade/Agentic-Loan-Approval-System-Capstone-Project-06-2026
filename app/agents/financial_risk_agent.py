"""Financial Risk Agent - analyzes financial risk."""

from typing import Any, Dict
from app.mcp.risk_server import RiskRulesMCPServer
import logging

logger = logging.getLogger(__name__)


class FinancialRiskAgent:
    """Agent for analyzing financial risk."""

    def __init__(self):
        """Initialize agent."""
        self.risk_server = RiskRulesMCPServer()

    def analyze(self, loan_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze financial risk.

        Args:
            loan_data: Loan application data

        Returns:
            Risk analysis results
        """
        try:
            logger.info("Starting Financial Risk Agent analysis")

            monthly_income = loan_data.get("monthly_income", 0)
            existing_liabilities = loan_data.get("existing_liabilities", 0)
            loan_amount = loan_data.get("loan_amount", 0)
            loan_tenure_months = loan_data.get("loan_tenure_months", 60)
            credit_score = loan_data.get("credit_score", 0)

            # Calculate proposed EMI
            proposed_emi = loan_amount / loan_tenure_months if loan_tenure_months > 0 else 0

            # Calculate DTI
            dti_result = self.risk_server.calculate_dti_ratio(
                monthly_income, existing_liabilities, proposed_emi
            )

            if "error" in dti_result:
                raise Exception(f"DTI calculation error: {dti_result['error']}")

            dti_ratio = dti_result.get("dti_ratio", 0)
            dti_risk = dti_result.get("risk_score", 0)
            dti_category = dti_result.get("category", "Unknown")

            # Calculate credit score risk
            credit_risk_result = self.risk_server.get_risk_factors(
                credit_score, loan_data.get("employment_type", "salaried")
            )

            credit_risk = credit_risk_result.get("credit_score_risk", 0)

            # Check loan amount risk
            loan_risk_result = self.risk_server.calculate_loan_amount_risk(
                loan_amount, monthly_income
            )

            loan_risk = loan_risk_result.get("loan_amount_risk", 0)

            # Check fraud indicators
            fraud_result = self.risk_server.check_fraud_indicators(loan_data)
            fraud_suspected = fraud_result.get("fraud_suspected", False)
            fraud_risk = fraud_result.get("fraud_risk_score", 0)
            fraud_reason = fraud_result.get("reason", "No indicators")

            # Calculate employment risk
            employment_risk_result = self.risk_server.get_risk_factors(
                credit_score, loan_data.get("employment_type", "salaried")
            )
            employment_risk = employment_risk_result.get("employment_risk", 0)

            # Calculate aggregate risk
            aggregate_result = self.risk_server.calculate_aggregate_risk(
                credit_risk, employment_risk, dti_risk, loan_risk, fraud_risk
            )

            if "error" in aggregate_result:
                raise Exception(f"Aggregate risk error: {aggregate_result['error']}")

            aggregate_risk = aggregate_result.get("aggregate_risk_score", 0)

            result = {
                "credit_risk": credit_risk,
                "dti_ratio": dti_ratio,
                "dti_risk": dti_risk,
                "dti_category": dti_category,
                "loan_amount_risk": loan_risk,
                "fraud_detected": fraud_suspected,
                "fraud_risk": fraud_risk,
                "fraud_reason": fraud_reason,
                "aggregate_risk": aggregate_risk,
                "reasoning": self._generate_reasoning(
                    credit_risk, dti_ratio, dti_category, loan_risk, fraud_suspected, fraud_reason
                ),
            }

            logger.info(f"Financial Risk Agent completed: aggregate_risk={aggregate_risk}")
            return result

        except Exception as e:
            logger.error(f"Error in Financial Risk Agent: {e}")
            return {"error": str(e)}

    @staticmethod
    def _generate_reasoning(
        credit_risk: float,
        dti_ratio: float,
        dti_category: str,
        loan_risk: float,
        fraud_suspected: bool,
        fraud_reason: str,
    ) -> str:
        """Generate reasoning for analysis."""
        fraud_status = f"⚠️ FRAUD SUSPECTED: {fraud_reason}" if fraud_suspected else "✓ No fraud indicators"

        reasoning = f"""
Financial Risk Analysis:
- Credit Risk Score: {credit_risk:.1f}/100
- Debt-to-Income Ratio: {dti_ratio:.2f}% ({dti_category})
- Loan Amount Risk: {loan_risk:.1f}/100
- Fraud Check: {fraud_status}

The applicant's financial profile shows {"high" if dti_ratio > 50 else "moderate" if dti_ratio > 30 else "low"} DTI ratio
and {"elevated" if credit_risk > 60 else "acceptable"} credit risk.
Loan amount risk is {"high" if loan_risk > 60 else "moderate" if loan_risk > 30 else "low"}.
"""
        return reasoning.strip()

    def cleanup(self):
        """Cleanup resources."""
        self.risk_server = None
