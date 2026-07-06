"""Business rules engine for loan decisions."""

from typing import Dict, Any, Tuple
from app.config import settings
from app.schemas.loan import EmploymentType
import logging

logger = logging.getLogger(__name__)


class BusinessRulesEngine:
    """Implements business rules for loan approval."""

    # Credit Score Risk Bands
    EXCELLENT_CREDIT = 750
    GOOD_CREDIT = 700
    AVERAGE_CREDIT = 650

    # Employment Risk Scores (0-100)
    EMPLOYMENT_RISK_SCORES = {
        EmploymentType.GOVERNMENT: 15,  # Very low risk
        EmploymentType.SALARIED: 25,    # Low risk
        EmploymentType.BUSINESS: 45,    # Medium risk
        EmploymentType.SELF_EMPLOYED: 50,  # Medium-high risk
    }

    # Income Stability Scores (0-100)
    INCOME_STABILITY_SCORES = {
        EmploymentType.GOVERNMENT: 90,
        EmploymentType.SALARIED: 80,
        EmploymentType.BUSINESS: 60,
        EmploymentType.SELF_EMPLOYED: 50,
    }

    @staticmethod
    def calculate_credit_score_risk(credit_score: int) -> Tuple[float, str]:
        """Calculate risk based on credit score.

        Returns: (risk_score, category)
        """
        if credit_score >= BusinessRulesEngine.EXCELLENT_CREDIT:
            return (10.0, "Excellent")
        elif credit_score >= BusinessRulesEngine.GOOD_CREDIT:
            return (25.0, "Good")
        elif credit_score >= BusinessRulesEngine.AVERAGE_CREDIT:
            return (45.0, "Average")
        else:
            return (75.0, "High Risk")

    @staticmethod
    def calculate_debt_to_income_ratio(
        monthly_income: float, existing_liabilities: float, proposed_emi: float
    ) -> Tuple[float, str]:
        """Calculate debt-to-income ratio and risk.

        Returns: (dti_ratio, risk_category)
        """
        if monthly_income <= 0:
            return (100.0, "Invalid Income")

        total_monthly_debt = existing_liabilities + proposed_emi
        dti_ratio = (total_monthly_debt / monthly_income) * 100

        if dti_ratio <= 30:
            return (dti_ratio, "Safe")
        elif dti_ratio <= 50:
            return (dti_ratio, "Moderate")
        else:
            return (dti_ratio, "High Risk")

    @staticmethod
    def calculate_dti_risk_score(dti_ratio: float) -> float:
        """Convert DTI ratio to risk score (0-100)."""
        if dti_ratio <= 30:
            return 10.0
        elif dti_ratio <= 40:
            return 30.0
        elif dti_ratio <= 50:
            return 50.0
        else:
            return 75.0

    @staticmethod
    def calculate_employment_risk(employment_type: EmploymentType) -> float:
        """Get employment risk score."""
        return float(BusinessRulesEngine.EMPLOYMENT_RISK_SCORES.get(employment_type, 50))

    @staticmethod
    def calculate_income_stability(employment_type: EmploymentType) -> float:
        """Get income stability score (0-100, higher is better)."""
        return float(BusinessRulesEngine.INCOME_STABILITY_SCORES.get(employment_type, 50))

    @staticmethod
    def calculate_loan_amount_risk(
        loan_amount: float, monthly_income: float
    ) -> Tuple[float, str]:
        """Calculate risk based on loan amount relative to income.

        Returns: (risk_score, category)
        """
        if monthly_income <= 0:
            return (80.0, "Invalid Income")

        loan_to_income_ratio = loan_amount / (monthly_income * 12)

        if loan_to_income_ratio <= 1.0:
            return (10.0, "Low")
        elif loan_to_income_ratio <= 2.0:
            return (30.0, "Moderate")
        elif loan_to_income_ratio <= 3.0:
            return (50.0, "High")
        else:
            return (75.0, "Very High")

    @staticmethod
    def check_fraud_indicators(applicant_data: Dict[str, Any]) -> Tuple[bool, str, float]:
        """Check for fraud indicators.

        Returns: (is_fraud_suspected, reason, fraud_risk_score)
        """
        fraud_score = 0.0
        reasons = []

        # Check for inconsistencies
        if applicant_data.get("credit_score", 0) < 300:
            fraud_score += 15
            reasons.append("Extremely low credit score")

        if applicant_data.get("monthly_income", 0) < 0:
            fraud_score += 25
            reasons.append("Invalid negative income")

        if applicant_data.get("age", 0) < 18 or applicant_data.get("age", 0) > 75:
            fraud_score += 20
            reasons.append("Age outside valid range")

        # Check for multiple large loans
        existing_liabilities = applicant_data.get("existing_liabilities", 0)
        if existing_liabilities > applicant_data.get("monthly_income", 1) * 100:
            fraud_score += 10
            reasons.append("Excessive existing liabilities")

        is_fraud_suspected = fraud_score > 40
        reason = "; ".join(reasons) if reasons else "No indicators"

        return is_fraud_suspected, reason, fraud_score

    @staticmethod
    def calculate_aggregate_risk_score(
        credit_score_risk: float,
        employment_risk: float,
        dti_risk: float,
        loan_amount_risk: float,
        fraud_risk: float,
    ) -> float:
        """Calculate aggregate risk score using weighted average.

        Weights:
        - Credit Score: 35%
        - Employment: 20%
        - DTI: 25%
        - Loan Amount: 15%
        - Fraud: 5%
        """
        aggregate = (
            (credit_score_risk * 0.35)
            + (employment_risk * 0.20)
            + (dti_risk * 0.25)
            + (loan_amount_risk * 0.15)
            + (fraud_risk * 0.05)
        )
        return min(100.0, max(0.0, aggregate))

    @staticmethod
    def make_decision(
        risk_score: float, applicant_data: Dict[str, Any]
    ) -> Tuple[str, float]:
        """Make loan decision based on risk score.

        Returns: (decision, confidence)
        decision: "approved", "rejected", or "manual_review"
        confidence: 0-100
        """
        is_fraud, _, _ = BusinessRulesEngine.check_fraud_indicators(applicant_data)

        if is_fraud:
            return ("rejected", 95.0)

        if risk_score <= settings.low_risk_threshold:
            # Low risk - approve with high confidence
            confidence = 90.0 + (30 - risk_score)
            return ("approved", min(99.0, confidence))

        elif risk_score >= settings.high_risk_threshold:
            # High risk - reject with high confidence
            confidence = 90.0 + (risk_score - 70)
            return ("rejected", min(99.0, confidence))

        else:
            # Borderline - manual review
            confidence = 50.0 + abs(risk_score - 50)
            return ("manual_review", confidence)

    @staticmethod
    def get_decision_factors(applicant_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate decision factors for explainability."""
        credit_score = applicant_data.get("credit_score", 0)
        employment_type = applicant_data.get("employment_type")
        monthly_income = applicant_data.get("monthly_income", 0)
        loan_amount = applicant_data.get("loan_amount", 0)
        existing_liabilities = applicant_data.get("existing_liabilities", 0)

        credit_risk, credit_category = BusinessRulesEngine.calculate_credit_score_risk(
            credit_score
        )

        employment_risk = BusinessRulesEngine.calculate_employment_risk(employment_type)
        income_stability = BusinessRulesEngine.calculate_income_stability(employment_type)

        proposed_emi = loan_amount / applicant_data.get("loan_tenure_months", 60)
        dti_ratio, dti_category = BusinessRulesEngine.calculate_debt_to_income_ratio(
            monthly_income, existing_liabilities, proposed_emi
        )
        dti_risk = BusinessRulesEngine.calculate_dti_risk_score(dti_ratio)

        loan_amount_risk, loan_amount_category = BusinessRulesEngine.calculate_loan_amount_risk(
            loan_amount, monthly_income
        )

        is_fraud, fraud_reason, fraud_risk = BusinessRulesEngine.check_fraud_indicators(
            applicant_data
        )

        aggregate_risk = BusinessRulesEngine.calculate_aggregate_risk_score(
            credit_risk, employment_risk, dti_risk, loan_amount_risk, fraud_risk
        )

        decision, confidence = BusinessRulesEngine.make_decision(aggregate_risk, applicant_data)

        return {
            "risk_score": aggregate_risk,
            "confidence": confidence,
            "decision": decision,
            "credit_score": {
                "score": credit_score,
                "risk": credit_risk,
                "category": credit_category,
            },
            "employment": {
                "type": employment_type,
                "risk": employment_risk,
                "stability": income_stability,
            },
            "debt_to_income": {
                "ratio": dti_ratio,
                "risk": dti_risk,
                "category": dti_category,
                "proposed_emi": proposed_emi,
            },
            "loan_amount": {
                "amount": loan_amount,
                "risk": loan_amount_risk,
                "category": loan_amount_category,
            },
            "fraud_check": {
                "suspected": is_fraud,
                "reason": fraud_reason,
                "risk": fraud_risk,
            },
        }
