"""MCP server for risk calculation rules."""

from typing import Any, Dict, List
from app.services.business_rules import BusinessRulesEngine
import logging

logger = logging.getLogger(__name__)


class RiskRulesMCPServer:
    """MCP server for risk calculation operations."""

    def calculate_dti_ratio(
        self, monthly_income: float, existing_liabilities: float, proposed_emi: float
    ) -> Dict[str, Any]:
        """Calculate debt-to-income ratio.

        Args:
            monthly_income: Monthly income
            existing_liabilities: Existing monthly liabilities
            proposed_emi: Proposed EMI

        Returns:
            DTI ratio and category
        """
        try:
            dti_ratio, category = BusinessRulesEngine.calculate_debt_to_income_ratio(
                monthly_income, existing_liabilities, proposed_emi
            )

            dti_risk = BusinessRulesEngine.calculate_dti_risk_score(dti_ratio)

            return {
                "dti_ratio": dti_ratio,
                "category": category,
                "risk_score": dti_risk,
            }

        except Exception as e:
            logger.error(f"Error calculating DTI: {e}")
            return {"error": str(e)}

    def get_risk_factors(self, credit_score: int, employment_type: str) -> Dict[str, Any]:
        """Get risk factors for applicant.

        Args:
            credit_score: Applicant's credit score
            employment_type: Type of employment

        Returns:
            Risk factors
        """
        try:
            from app.schemas.loan import EmploymentType

            credit_risk, credit_category = BusinessRulesEngine.calculate_credit_score_risk(
                credit_score
            )
            employment_risk = BusinessRulesEngine.calculate_employment_risk(
                EmploymentType(employment_type)
            )
            income_stability = BusinessRulesEngine.calculate_income_stability(
                EmploymentType(employment_type)
            )

            return {
                "credit_score_risk": credit_risk,
                "credit_category": credit_category,
                "employment_risk": employment_risk,
                "income_stability": income_stability,
            }

        except Exception as e:
            logger.error(f"Error getting risk factors: {e}")
            return {"error": str(e)}

    def check_fraud_indicators(self, applicant_data: Dict[str, Any]) -> Dict[str, Any]:
        """Check for fraud indicators.

        Args:
            applicant_data: Applicant information

        Returns:
            Fraud check result
        """
        try:
            is_fraud, reason, fraud_risk = BusinessRulesEngine.check_fraud_indicators(
                applicant_data
            )

            return {
                "fraud_suspected": is_fraud,
                "reason": reason,
                "fraud_risk_score": fraud_risk,
            }

        except Exception as e:
            logger.error(f"Error checking fraud: {e}")
            return {"error": str(e)}

    def calculate_loan_amount_risk(
        self, loan_amount: float, monthly_income: float
    ) -> Dict[str, Any]:
        """Calculate loan amount risk.

        Args:
            loan_amount: Proposed loan amount
            monthly_income: Monthly income

        Returns:
            Loan amount risk
        """
        try:
            risk_score, category = BusinessRulesEngine.calculate_loan_amount_risk(
                loan_amount, monthly_income
            )

            return {
                "loan_amount_risk": risk_score,
                "category": category,
            }

        except Exception as e:
            logger.error(f"Error calculating loan amount risk: {e}")
            return {"error": str(e)}

    def calculate_aggregate_risk(
        self,
        credit_score_risk: float,
        employment_risk: float,
        dti_risk: float,
        loan_amount_risk: float,
        fraud_risk: float,
    ) -> Dict[str, float]:
        """Calculate aggregate risk score.

        Args:
            credit_score_risk: Credit score risk
            employment_risk: Employment risk
            dti_risk: DTI risk
            loan_amount_risk: Loan amount risk
            fraud_risk: Fraud risk

        Returns:
            Aggregate risk score
        """
        try:
            aggregate = BusinessRulesEngine.calculate_aggregate_risk_score(
                credit_score_risk, employment_risk, dti_risk, loan_amount_risk, fraud_risk
            )

            return {"aggregate_risk_score": aggregate}

        except Exception as e:
            logger.error(f"Error calculating aggregate risk: {e}")
            return {"error": str(e)}
