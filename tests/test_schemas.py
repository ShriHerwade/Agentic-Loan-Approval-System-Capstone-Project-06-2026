"""Unit tests for Pydantic schemas."""

import pytest
from pydantic import ValidationError
from app.schemas.loan import LoanApplicationCreate, EmploymentType
from app.schemas.applicant import ApplicantCreate


class TestApplicantSchema:
    """Test applicant schema validation."""

    def test_valid_applicant(self):
        """Test creating valid applicant."""
        data = {
            "applicant_id": "APP-001",
            "name": "John Doe",
            "age": 35,
            "pan": "ABCDE1234F",
            "aadhar": "123456789012",
            "location": "Mumbai",
        }
        applicant = ApplicantCreate(**data)
        assert applicant.name == "John Doe"
        assert applicant.age == 35

    def test_invalid_age_too_young(self):
        """Test age validation - too young."""
        data = {
            "applicant_id": "APP-001",
            "name": "John Doe",
            "age": 17,
            "pan": "ABCDE1234F",
            "aadhar": "123456789012",
            "location": "Mumbai",
        }
        with pytest.raises(ValidationError):
            ApplicantCreate(**data)

    def test_invalid_age_too_old(self):
        """Test age validation - too old."""
        data = {
            "applicant_id": "APP-001",
            "name": "John Doe",
            "age": 76,
            "pan": "ABCDE1234F",
            "aadhar": "123456789012",
            "location": "Mumbai",
        }
        with pytest.raises(ValidationError):
            ApplicantCreate(**data)


class TestLoanApplicationSchema:
    """Test loan application schema validation."""

    def test_valid_loan_application(self):
        """Test creating valid loan application."""
        data = {
            "applicant_id": 1,
            "monthly_income": 5000.0,
            "employment_type": EmploymentType.SALARIED,
            "credit_score": 750,
            "existing_liabilities": 1000.0,
            "loan_amount": 50000.0,
            "loan_tenure_months": 60,
            "purpose": "Home",
        }
        loan = LoanApplicationCreate(**data)
        assert loan.loan_amount == 50000.0
        assert loan.employment_type == EmploymentType.SALARIED

    def test_invalid_negative_income(self):
        """Test negative income validation."""
        data = {
            "applicant_id": 1,
            "monthly_income": -5000.0,
            "employment_type": EmploymentType.SALARIED,
            "credit_score": 750,
            "existing_liabilities": 1000.0,
            "loan_amount": 50000.0,
            "loan_tenure_months": 60,
            "purpose": "Home",
        }
        with pytest.raises(ValidationError):
            LoanApplicationCreate(**data)

    def test_invalid_credit_score_too_high(self):
        """Test credit score validation - too high."""
        data = {
            "applicant_id": 1,
            "monthly_income": 5000.0,
            "employment_type": EmploymentType.SALARIED,
            "credit_score": 1000,
            "existing_liabilities": 1000.0,
            "loan_amount": 50000.0,
            "loan_tenure_months": 60,
            "purpose": "Home",
        }
        with pytest.raises(ValidationError):
            LoanApplicationCreate(**data)

    def test_invalid_zero_loan_amount(self):
        """Test zero loan amount validation."""
        data = {
            "applicant_id": 1,
            "monthly_income": 5000.0,
            "employment_type": EmploymentType.SALARIED,
            "credit_score": 750,
            "existing_liabilities": 1000.0,
            "loan_amount": 0.0,
            "loan_tenure_months": 60,
            "purpose": "Home",
        }
        with pytest.raises(ValidationError):
            LoanApplicationCreate(**data)

    def test_invalid_zero_tenure(self):
        """Test zero tenure validation."""
        data = {
            "applicant_id": 1,
            "monthly_income": 5000.0,
            "employment_type": EmploymentType.SALARIED,
            "credit_score": 750,
            "existing_liabilities": 1000.0,
            "loan_amount": 50000.0,
            "loan_tenure_months": 0,
            "purpose": "Home",
        }
        with pytest.raises(ValidationError):
            LoanApplicationCreate(**data)
