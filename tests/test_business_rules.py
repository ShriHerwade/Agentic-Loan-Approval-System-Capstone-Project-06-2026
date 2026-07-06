"""Unit tests for business rules engine."""

import pytest
from app.services.business_rules import BusinessRulesEngine
from app.schemas.loan import EmploymentType


class TestCreditScoreRisk:
    """Test credit score risk calculation."""

    def test_excellent_credit(self):
        """Test excellent credit score."""
        risk, category = BusinessRulesEngine.calculate_credit_score_risk(800)
        assert risk == 10.0
        assert category == "Excellent"

    def test_good_credit(self):
        """Test good credit score."""
        risk, category = BusinessRulesEngine.calculate_credit_score_risk(720)
        assert risk == 25.0
        assert category == "Good"

    def test_average_credit(self):
        """Test average credit score."""
        risk, category = BusinessRulesEngine.calculate_credit_score_risk(670)
        assert risk == 45.0
        assert category == "Average"

    def test_high_risk_credit(self):
        """Test high risk credit score."""
        risk, category = BusinessRulesEngine.calculate_credit_score_risk(500)
        assert risk == 75.0
        assert category == "High Risk"


class TestDebtToIncomeRatio:
    """Test DTI ratio calculation."""

    def test_safe_dti(self):
        """Test safe DTI ratio."""
        dti, category = BusinessRulesEngine.calculate_debt_to_income_ratio(5000, 500, 500)
        assert dti <= 30
        assert category == "Safe"

    def test_moderate_dti(self):
        """Test moderate DTI ratio."""
        dti, category = BusinessRulesEngine.calculate_debt_to_income_ratio(5000, 500, 1000)
        assert 30 < dti <= 50
        assert category == "Moderate"

    def test_high_dti(self):
        """Test high DTI ratio."""
        dti, category = BusinessRulesEngine.calculate_debt_to_income_ratio(5000, 500, 3000)
        assert dti > 50
        assert category == "High Risk"


class TestEmploymentRisk:
    """Test employment risk calculation."""

    def test_government_risk(self):
        """Test government employment risk."""
        risk = BusinessRulesEngine.calculate_employment_risk(EmploymentType.GOVERNMENT)
        assert risk == 15.0

    def test_salaried_risk(self):
        """Test salaried employment risk."""
        risk = BusinessRulesEngine.calculate_employment_risk(EmploymentType.SALARIED)
        assert risk == 25.0

    def test_business_risk(self):
        """Test business employment risk."""
        risk = BusinessRulesEngine.calculate_employment_risk(EmploymentType.BUSINESS)
        assert risk == 45.0

    def test_self_employed_risk(self):
        """Test self-employed risk."""
        risk = BusinessRulesEngine.calculate_employment_risk(EmploymentType.SELF_EMPLOYED)
        assert risk == 50.0


class TestFraudDetection:
    """Test fraud detection."""

    def test_no_fraud(self):
        """Test applicant without fraud indicators."""
        data = {
            "credit_score": 750,
            "monthly_income": 5000,
            "age": 35,
            "existing_liabilities": 1000,
        }
        is_fraud, reason, score = BusinessRulesEngine.check_fraud_indicators(data)
        assert is_fraud is False
        assert score == 0.0

    def test_fraud_very_low_credit(self):
        """Test fraud with very low credit score."""
        data = {
            "credit_score": 200,
            "monthly_income": 5000,
            "age": 35,
            "existing_liabilities": 1000,
        }
        is_fraud, reason, score = BusinessRulesEngine.check_fraud_indicators(data)
        assert is_fraud is True or score > 0

    def test_fraud_invalid_age(self):
        """Test fraud with invalid age."""
        data = {
            "credit_score": 750,
            "monthly_income": 5000,
            "age": 80,
            "existing_liabilities": 1000,
        }
        is_fraud, reason, score = BusinessRulesEngine.check_fraud_indicators(data)
        assert is_fraud is True or score > 0


class TestDecisionMaking:
    """Test loan decision making."""

    def test_approve_low_risk(self):
        """Test approval for low risk applicant."""
        data = {
            "credit_score": 800,
            "monthly_income": 5000,
            "employment_type": EmploymentType.SALARIED,
            "loan_amount": 50000,
            "existing_liabilities": 500,
            "age": 35,
        }
        decision, confidence = BusinessRulesEngine.make_decision(15.0, data)
        assert decision == "approved"
        assert confidence > 50

    def test_reject_high_risk(self):
        """Test rejection for high risk applicant."""
        data = {
            "credit_score": 400,
            "monthly_income": 2000,
            "employment_type": EmploymentType.SELF_EMPLOYED,
            "loan_amount": 100000,
            "existing_liabilities": 3000,
            "age": 35,
        }
        decision, confidence = BusinessRulesEngine.make_decision(85.0, data)
        assert decision == "rejected"
        assert confidence > 50

    def test_manual_review_borderline(self):
        """Test manual review for borderline applicant."""
        data = {
            "credit_score": 650,
            "monthly_income": 4000,
            "employment_type": EmploymentType.SALARIED,
            "loan_amount": 60000,
            "existing_liabilities": 1500,
            "age": 35,
        }
        decision, confidence = BusinessRulesEngine.make_decision(50.0, data)
        assert decision == "manual_review"
