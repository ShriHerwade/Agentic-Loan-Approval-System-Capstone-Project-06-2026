"""Pydantic schemas module."""

from app.schemas.applicant import ApplicantCreate, ApplicantResponse
from app.schemas.loan import (
    LoanApplicationCreate,
    LoanApplicationResponse,
    EmploymentType,
    LoanStatus,
)
from app.schemas.decision import (
    DecisionCreate,
    DecisionResponse,
    LoanDecisionResponse,
    DashboardStats,
    ApplicationStatus,
)

__all__ = [
    "ApplicantCreate",
    "ApplicantResponse",
    "LoanApplicationCreate",
    "LoanApplicationResponse",
    "EmploymentType",
    "LoanStatus",
    "DecisionCreate",
    "DecisionResponse",
    "LoanDecisionResponse",
    "DashboardStats",
    "ApplicationStatus",
]
