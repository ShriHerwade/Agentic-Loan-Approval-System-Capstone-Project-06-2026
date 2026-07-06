"""Pydantic schemas for Decision and related data."""

from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field


class DecisionType(str, Enum):
    """Decision type enum."""
    APPROVED = "approved"
    REJECTED = "rejected"
    MANUAL_REVIEW = "manual_review"


class AgentExecutionStatus(str, Enum):
    """Agent execution status."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class DecisionBase(BaseModel):
    """Base decision schema."""
    decision: DecisionType
    risk_score: float = Field(..., ge=0, le=100)
    confidence: float = Field(..., ge=0, le=100)


class DecisionCreate(DecisionBase):
    """Schema for creating decision."""
    applicant_profile_score: Optional[float] = None
    financial_risk_score: Optional[float] = None
    decision_factors: Optional[str] = None
    claude_explanation: Optional[str] = None


class DecisionResponse(DecisionBase):
    """Schema for decision response."""
    id: int
    loan_id: int
    applicant_profile_score: Optional[float]
    financial_risk_score: Optional[float]
    decision_factors: Optional[str]
    claude_explanation: Optional[str]
    decision_timestamp: datetime
    created_at: datetime

    class Config:
        from_attributes = True


class AgentExecution(BaseModel):
    """Agent execution tracking."""
    agent_name: str
    status: AgentExecutionStatus
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    started_at: datetime
    completed_at: Optional[datetime] = None
    duration_seconds: Optional[float] = None

    class Config:
        from_attributes = True


class LoanDecisionResponse(BaseModel):
    """Complete response for loan decision."""
    loan_id: str
    decision: DecisionType
    risk_score: float
    confidence: float
    applicant_profile_score: Optional[float]
    financial_risk_score: Optional[float]
    decision_factors: Optional[Dict[str, Any]]
    claude_explanation: str
    agent_executions: List[AgentExecution]
    decision_timestamp: datetime


class DashboardStats(BaseModel):
    """Dashboard statistics."""
    total_applications: int
    approved: int
    rejected: int
    manual_review: int
    pending: int
    average_risk_score: Optional[float] = None
    approval_rate: Optional[float] = None
    rejection_rate: Optional[float] = None


class ApplicationStatus(BaseModel):
    """Application status overview."""
    loan_id: str
    applicant_id: str
    applicant_name: str
    loan_amount: float
    credit_score: int
    employment_type: str
    status: str
    risk_score: Optional[float]
    decision_timestamp: Optional[datetime]
