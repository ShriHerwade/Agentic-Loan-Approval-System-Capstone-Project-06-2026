"""Repository pattern for database access."""

from typing import List, Optional, Generic, TypeVar, Type
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.database.models import (
    Applicant,
    LoanApplication,
    DecisionHistory,
    AgentExecution,
    AuditLog,
    LoanStatusEnum,
)
import logging

logger = logging.getLogger(__name__)

T = TypeVar("T")


class BaseRepository(Generic[T]):
    """Base repository with common CRUD operations."""

    def __init__(self, db: Session, model: Type[T]):
        self.db = db
        self.model = model

    def create(self, obj_in: dict) -> T:
        """Create a new object."""
        db_obj = self.model(**obj_in)
        self.db.add(db_obj)
        self.db.commit()
        self.db.refresh(db_obj)
        return db_obj

    def get_by_id(self, id: int) -> Optional[T]:
        """Get object by ID."""
        return self.db.query(self.model).filter(self.model.id == id).first()

    def get_all(self, skip: int = 0, limit: int = 100) -> List[T]:
        """Get all objects with pagination."""
        return self.db.query(self.model).offset(skip).limit(limit).all()

    def update(self, id: int, obj_in: dict) -> Optional[T]:
        """Update an object."""
        db_obj = self.get_by_id(id)
        if db_obj:
            for key, value in obj_in.items():
                setattr(db_obj, key, value)
            self.db.commit()
            self.db.refresh(db_obj)
        return db_obj

    def delete(self, id: int) -> bool:
        """Delete an object."""
        db_obj = self.get_by_id(id)
        if db_obj:
            self.db.delete(db_obj)
            self.db.commit()
            return True
        return False


class ApplicantRepository(BaseRepository[Applicant]):
    """Repository for Applicant model."""

    def __init__(self, db: Session):
        super().__init__(db, Applicant)

    def get_by_applicant_id(self, applicant_id: str) -> Optional[Applicant]:
        """Get applicant by applicant_id."""
        return self.db.query(Applicant).filter(Applicant.applicant_id == applicant_id).first()

    def get_by_pan(self, pan: str) -> Optional[Applicant]:
        """Get applicant by PAN."""
        return self.db.query(Applicant).filter(Applicant.pan == pan).first()

    def get_by_aadhar(self, aadhar: str) -> Optional[Applicant]:
        """Get applicant by Aadhar."""
        return self.db.query(Applicant).filter(Applicant.aadhar == aadhar).first()


class LoanApplicationRepository(BaseRepository[LoanApplication]):
    """Repository for LoanApplication model."""

    def __init__(self, db: Session):
        super().__init__(db, LoanApplication)

    def get_by_loan_id(self, loan_id: str) -> Optional[LoanApplication]:
        """Get loan application by loan_id."""
        return (
            self.db.query(LoanApplication)
            .filter(LoanApplication.loan_id == loan_id)
            .first()
        )

    def get_by_applicant_id(self, applicant_id: int) -> List[LoanApplication]:
        """Get all loans for an applicant."""
        return (
            self.db.query(LoanApplication)
            .filter(LoanApplication.applicant_id == applicant_id)
            .order_by(desc(LoanApplication.created_at))
            .all()
        )

    def get_recent(self, limit: int = 10) -> List[LoanApplication]:
        """Get recent loan applications."""
        return (
            self.db.query(LoanApplication)
            .order_by(desc(LoanApplication.created_at))
            .limit(limit)
            .all()
        )

    def get_by_status(
        self, status: LoanStatusEnum, skip: int = 0, limit: int = 100
    ) -> List[LoanApplication]:
        """Get loans by status."""
        return (
            self.db.query(LoanApplication)
            .filter(LoanApplication.status == status)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_pending_count(self) -> int:
        """Get count of pending applications."""
        return (
            self.db.query(LoanApplication)
            .filter(LoanApplication.status == LoanStatusEnum.PENDING)
            .count()
        )

    def get_approved_count(self) -> int:
        """Get count of approved applications."""
        return (
            self.db.query(LoanApplication)
            .filter(LoanApplication.status == LoanStatusEnum.APPROVED)
            .count()
        )

    def get_rejected_count(self) -> int:
        """Get count of rejected applications."""
        return (
            self.db.query(LoanApplication)
            .filter(LoanApplication.status == LoanStatusEnum.REJECTED)
            .count()
        )

    def get_manual_review_count(self) -> int:
        """Get count of manual review applications."""
        return (
            self.db.query(LoanApplication)
            .filter(LoanApplication.status == LoanStatusEnum.MANUAL_REVIEW)
            .count()
        )


class DecisionHistoryRepository(BaseRepository[DecisionHistory]):
    """Repository for DecisionHistory model."""

    def __init__(self, db: Session):
        super().__init__(db, DecisionHistory)

    def get_by_loan_id(self, loan_id: int) -> List[DecisionHistory]:
        """Get all decision history for a loan."""
        return (
            self.db.query(DecisionHistory)
            .filter(DecisionHistory.loan_id == loan_id)
            .order_by(desc(DecisionHistory.decision_timestamp))
            .all()
        )

    def get_latest_by_loan_id(self, loan_id: int) -> Optional[DecisionHistory]:
        """Get latest decision for a loan."""
        return (
            self.db.query(DecisionHistory)
            .filter(DecisionHistory.loan_id == loan_id)
            .order_by(desc(DecisionHistory.decision_timestamp))
            .first()
        )


class AgentExecutionRepository(BaseRepository[AgentExecution]):
    """Repository for AgentExecution model."""

    def __init__(self, db: Session):
        super().__init__(db, AgentExecution)

    def get_by_loan_id(self, loan_id: int) -> List[AgentExecution]:
        """Get all agent executions for a loan."""
        return (
            self.db.query(AgentExecution)
            .filter(AgentExecution.loan_id == loan_id)
            .order_by(AgentExecution.started_at)
            .all()
        )

    def get_by_loan_and_agent(self, loan_id: int, agent_name: str) -> Optional[AgentExecution]:
        """Get execution for specific agent and loan."""
        return (
            self.db.query(AgentExecution)
            .filter(
                AgentExecution.loan_id == loan_id, AgentExecution.agent_name == agent_name
            )
            .order_by(desc(AgentExecution.started_at))
            .first()
        )


class AuditLogRepository(BaseRepository[AuditLog]):
    """Repository for AuditLog model."""

    def __init__(self, db: Session):
        super().__init__(db, AuditLog)

    def get_by_loan_id(self, loan_id: int, skip: int = 0, limit: int = 100) -> List[AuditLog]:
        """Get audit logs for a loan."""
        return (
            self.db.query(AuditLog)
            .filter(AuditLog.loan_id == loan_id)
            .order_by(desc(AuditLog.created_at))
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_by_action(
        self, action: str, skip: int = 0, limit: int = 100
    ) -> List[AuditLog]:
        """Get audit logs by action type."""
        return (
            self.db.query(AuditLog)
            .filter(AuditLog.action == action)
            .order_by(desc(AuditLog.created_at))
            .offset(skip)
            .limit(limit)
            .all()
        )

    def log_action(self, action: str, loan_id: Optional[int] = None, details: Optional[str] = None):
        """Create an audit log entry."""
        return self.create({
            "action": action,
            "loan_id": loan_id,
            "details": details,
            "actor": "system",
        })
