"""Pydantic schemas for Loan Application."""

from typing import Optional
from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field, validator


class EmploymentType(str, Enum):
    """Employment type enum."""
    SALARIED = "salaried"
    SELF_EMPLOYED = "self_employed"
    BUSINESS = "business"
    GOVERNMENT = "government"


class LoanStatus(str, Enum):
    """Loan status enum."""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    MANUAL_REVIEW = "manual_review"


class LoanApplicationBase(BaseModel):
    """Base loan application schema."""
    applicant_id: int
    monthly_income: float = Field(..., gt=0)
    employment_type: EmploymentType
    credit_score: int = Field(..., ge=0, le=900)
    existing_liabilities: float = Field(default=0.0, ge=0)
    loan_amount: float = Field(..., gt=0)
    loan_tenure_months: int = Field(..., gt=0)
    purpose: str = Field(..., min_length=1, max_length=255)


class LoanApplicationCreate(LoanApplicationBase):
    """Schema for creating loan application."""
    pass


class LoanApplicationUpdate(BaseModel):
    """Schema for updating loan application."""
    status: Optional[LoanStatus] = None
    risk_score: Optional[float] = None
    confidence: Optional[float] = None


class LoanApplicationResponse(LoanApplicationBase):
    """Schema for loan application response."""
    id: int
    loan_id: str
    status: LoanStatus
    risk_score: Optional[float]
    confidence: Optional[float]
    application_timestamp: datetime
    decision_timestamp: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class LoanApplicationDetail(LoanApplicationResponse):
    """Detailed loan application response with related data."""
    pass
