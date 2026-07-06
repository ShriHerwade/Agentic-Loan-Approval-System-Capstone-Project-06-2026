"""SQLAlchemy ORM models for loan approval system."""

from datetime import datetime
from typing import Optional
from sqlalchemy import Column, Integer, String, Float, DateTime, Text, ForeignKey, Boolean, Enum
from sqlalchemy.orm import relationship
from app.database.base import Base
import enum


class ApplicantStatusEnum(str, enum.Enum):
    """Applicant status enumeration."""
    ACTIVE = "active"
    REJECTED = "rejected"
    APPROVED = "approved"


class LoanStatusEnum(str, enum.Enum):
    """Loan application status enumeration."""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    MANUAL_REVIEW = "manual_review"


class EmploymentTypeEnum(str, enum.Enum):
    """Employment type enumeration."""
    SALARIED = "salaried"
    SELF_EMPLOYED = "self_employed"
    BUSINESS = "business"
    GOVERNMENT = "government"


class Applicant(Base):
    """Applicant personal information."""
    __tablename__ = "applicants"

    id = Column(Integer, primary_key=True, index=True)
    applicant_id = Column(String(50), unique=True, index=True, nullable=False)
    name = Column(String(255), nullable=False)
    age = Column(Integer, nullable=False)
    pan = Column(String(10), unique=True, index=True, nullable=False)
    aadhar = Column(String(12), unique=True, index=True, nullable=False)
    location = Column(String(255), nullable=False)
    status = Column(Enum(ApplicantStatusEnum), default=ApplicantStatusEnum.ACTIVE)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    loan_applications = relationship("LoanApplication", back_populates="applicant")

    def __repr__(self):
        return f"<Applicant {self.applicant_id}: {self.name}>"


class LoanApplication(Base):
    """Main loan application record."""
    __tablename__ = "loan_applications"

    id = Column(Integer, primary_key=True, index=True)
    loan_id = Column(String(50), unique=True, index=True, nullable=False)
    applicant_id = Column(Integer, ForeignKey("applicants.id"), nullable=False)

    # Financial Information
    monthly_income = Column(Float, nullable=False)
    employment_type = Column(Enum(EmploymentTypeEnum), nullable=False)
    credit_score = Column(Integer, nullable=False)
    existing_liabilities = Column(Float, default=0.0)

    # Loan Details
    loan_amount = Column(Float, nullable=False)
    loan_tenure_months = Column(Integer, nullable=False)
    purpose = Column(String(255), nullable=False)

    # Decision Information
    status = Column(Enum(LoanStatusEnum), default=LoanStatusEnum.PENDING)
    risk_score = Column(Float, nullable=True)
    confidence = Column(Float, nullable=True)

    # Timestamps
    application_timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    decision_timestamp = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    applicant = relationship("Applicant", back_populates="loan_applications")
    decision_history = relationship("DecisionHistory", back_populates="loan_application")
    agent_executions = relationship("AgentExecution", back_populates="loan_application")
    audit_logs = relationship("AuditLog", back_populates="loan_application")

    def __repr__(self):
        return f"<LoanApplication {self.loan_id}: {self.status.value}>"


class DecisionHistory(Base):
    """Audit trail for loan decision."""
    __tablename__ = "decision_history"

    id = Column(Integer, primary_key=True, index=True)
    loan_id = Column(Integer, ForeignKey("loan_applications.id"), nullable=False)
    decision = Column(Enum(LoanStatusEnum), nullable=False)
    risk_score = Column(Float, nullable=False)
    confidence = Column(Float, nullable=False)

    # Decision Factors
    applicant_profile_score = Column(Float, nullable=True)
    financial_risk_score = Column(Float, nullable=True)
    decision_factors = Column(Text, nullable=True)  # JSON string
    claude_explanation = Column(Text, nullable=True)

    # Timestamps
    decision_timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    loan_application = relationship("LoanApplication", back_populates="decision_history")

    def __repr__(self):
        return f"<DecisionHistory {self.loan_id}: {self.decision.value}>"


class AgentExecution(Base):
    """Track individual agent execution."""
    __tablename__ = "agent_executions"

    id = Column(Integer, primary_key=True, index=True)
    loan_id = Column(Integer, ForeignKey("loan_applications.id"), nullable=False)
    agent_name = Column(String(100), nullable=False)
    status = Column(String(50), nullable=False)  # 'pending', 'running', 'completed', 'failed'

    # Results
    result = Column(Text, nullable=True)  # JSON string
    error = Column(Text, nullable=True)

    # Timing
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    duration_seconds = Column(Float, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    loan_application = relationship("LoanApplication", back_populates="agent_executions")

    def __repr__(self):
        return f"<AgentExecution {self.agent_name}: {self.status}>"


class AuditLog(Base):
    """System-level audit logging."""
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    loan_id = Column(Integer, ForeignKey("loan_applications.id"), nullable=True)
    action = Column(String(255), nullable=False)
    details = Column(Text, nullable=True)  # JSON string
    actor = Column(String(100), default="system")

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    loan_application = relationship("LoanApplication", back_populates="audit_logs")

    def __repr__(self):
        return f"<AuditLog {self.action}: {self.created_at}>"
