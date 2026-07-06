"""FastAPI route handlers for loan approval system."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import List
from app.database import get_db
from app.database.repositories import (
    LoanApplicationRepository,
    ApplicantRepository,
    DecisionHistoryRepository,
    AuditLogRepository,
)
from app.schemas import (
    LoanApplicationCreate,
    LoanApplicationResponse,
    ApplicationStatus,
    DashboardStats,
    ApplicantCreate,
    ApplicantResponse,
)
from app.database.models import LoanStatusEnum
from pydantic import BaseModel
from app.services.business_rules import BusinessRulesEngine
import logging
import uuid
from datetime import datetime

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1")


class ManualApprovalRequest(BaseModel):
    notes: str = ""


class ManualRejectionRequest(BaseModel):
    reason: str = ""


@router.post("/applicant", response_model=ApplicantResponse)
async def create_applicant(
    applicant: ApplicantCreate,
    db: Session = Depends(get_db),
):
    """Create a new applicant."""
    try:
        applicant_repo = ApplicantRepository(db)

        # Check if applicant with same external ID already exists
        existing = applicant_repo.db.query(applicant_repo.model).filter(
            applicant_repo.model.applicant_id == applicant.applicant_id
        ).first()

        if existing:
            logger.warning(f"Applicant already exists: {applicant.applicant_id}")
            return ApplicantResponse.model_validate(existing)

        # Create new applicant
        applicant_data = applicant.model_dump()
        db_applicant = applicant_repo.create(applicant_data)
        db.commit()

        logger.info(f"Applicant created: {applicant.applicant_id} (ID: {db_applicant.id})")
        return ApplicantResponse.model_validate(db_applicant)

    except Exception as e:
        try:
            db.rollback()
        except:
            pass

        error_msg = str(e)
        logger.error(f"Error creating applicant: {error_msg}")

        # Check for integrity/duplicate errors - check both original and lowercase
        if "Duplicate entry" in error_msg or "duplicate entry" in error_msg.lower() or "UNIQUE" in error_msg or "unique" in error_msg.lower():
            if "aadhar" in error_msg.lower():
                raise HTTPException(status_code=409, detail="Aadhar number already exists. Please use a unique Aadhar number.")
            elif "pan" in error_msg.lower():
                raise HTTPException(status_code=409, detail="PAN already exists. Please use a unique PAN.")
            elif "applicant_id" in error_msg.lower():
                raise HTTPException(status_code=409, detail="Applicant ID already exists. Please use a unique Applicant ID.")
            else:
                raise HTTPException(status_code=409, detail="Duplicate entry found. Please ensure PAN, Aadhar, and Applicant ID are unique.")

        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/loan/apply", response_model=LoanApplicationResponse)
async def submit_loan_application(
    application: LoanApplicationCreate,
    db: Session = Depends(get_db),
):
    """Submit a new loan application."""
    try:
        # Validate applicant exists
        applicant_repo = ApplicantRepository(db)
        applicant = applicant_repo.get_by_id(application.applicant_id)

        if not applicant:
            logger.warning(f"Applicant not found: {application.applicant_id}")
            raise HTTPException(status_code=404, detail="Applicant not found")

        # Create loan application
        loan_id = f"LOAN-{uuid.uuid4().hex[:12].upper()}"
        loan_data = {
            **application.model_dump(),
            "loan_id": loan_id,
            "status": "pending",
            "application_timestamp": datetime.utcnow(),
        }

        loan_repo = LoanApplicationRepository(db)
        db_loan = loan_repo.create(loan_data)
        db.commit()

        logger.info(f"Loan application created: {loan_id}")

        # Process application through LangGraph workflow
        try:
            logger.info(f"Starting workflow processing for {loan_id}")
            from app.services.loan_service import LoanService
            service = LoanService(db)
            result = service.process_application(loan_id)
            logger.info(f"Workflow processing completed: {result}")
        except Exception as e:
            logger.error(f"Error processing workflow: {e}", exc_info=True)

        return LoanApplicationResponse.model_validate(db_loan)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error submitting loan application: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/loan/{loan_id}", response_model=LoanApplicationResponse)
async def get_loan_application(
    loan_id: str,
    db: Session = Depends(get_db),
):
    """Get loan application details."""
    try:
        loan_repo = LoanApplicationRepository(db)
        db_loan = loan_repo.get_by_loan_id(loan_id)

        if not db_loan:
            logger.warning(f"Loan not found: {loan_id}")
            raise HTTPException(status_code=404, detail="Loan application not found")

        return LoanApplicationResponse.model_validate(db_loan)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving loan application: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/dashboard", response_model=DashboardStats)
async def get_dashboard_stats(
    db: Session = Depends(get_db),
):
    """Get dashboard statistics."""
    try:
        loan_repo = LoanApplicationRepository(db)

        total = loan_repo.db.query(loan_repo.model).count()
        approved = loan_repo.get_approved_count()
        rejected = loan_repo.get_rejected_count()
        manual_review = loan_repo.get_manual_review_count()
        pending = loan_repo.get_pending_count()

        # Calculate average risk score
        loans = loan_repo.get_all(skip=0, limit=1000)
        risk_scores = [l.risk_score for l in loans if l.risk_score is not None]
        avg_risk = sum(risk_scores) / len(risk_scores) if risk_scores else None

        approval_rate = (approved / total * 100) if total > 0 else None
        rejection_rate = (rejected / total * 100) if total > 0 else None

        return DashboardStats(
            total_applications=total,
            approved=approved,
            rejected=rejected,
            manual_review=manual_review,
            pending=pending,
            average_risk_score=avg_risk,
            approval_rate=approval_rate,
            rejection_rate=rejection_rate,
        )

    except Exception as e:
        logger.error(f"Error retrieving dashboard stats: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/applications", response_model=List[ApplicationStatus])
async def get_recent_applications(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """Get recent applications."""
    try:
        loan_repo = LoanApplicationRepository(db)
        loans = loan_repo.get_recent(limit=limit)

        result = []
        for loan in loans:
            result.append(
                ApplicationStatus(
                    loan_id=loan.loan_id,
                    applicant_id=loan.applicant.applicant_id,
                    applicant_name=loan.applicant.name,
                    loan_amount=loan.loan_amount,
                    credit_score=loan.credit_score,
                    employment_type=loan.employment_type.value,
                    status=loan.status.value,
                    risk_score=loan.risk_score,
                    decision_timestamp=loan.decision_timestamp,
                )
            )

        return result

    except Exception as e:
        logger.error(f"Error retrieving applications: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.patch("/loan/{loan_id}/approve", response_model=LoanApplicationResponse)
async def approve_loan(
    loan_id: str,
    request: ManualApprovalRequest,
    db: Session = Depends(get_db),
):
    """Approve a loan application (manual review)."""
    try:
        loan_repo = LoanApplicationRepository(db)
        db_loan = loan_repo.get_by_loan_id(loan_id)

        if not db_loan:
            logger.warning(f"Loan not found: {loan_id}")
            raise HTTPException(status_code=404, detail="Loan application not found")

        db_loan.status = LoanStatusEnum.APPROVED
        db_loan.decision_timestamp = datetime.utcnow()
        db.commit()

        audit_repo = AuditLogRepository(db)
        audit_repo.log_action(
            "MANUAL_APPROVAL",
            loan_id=db_loan.id,
            details=f"Manual approval by human reviewer. Notes: {request.notes}",
        )

        logger.info(f"Loan manually approved: {loan_id}")
        return LoanApplicationResponse.model_validate(db_loan)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error approving loan: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.patch("/loan/{loan_id}/reject", response_model=LoanApplicationResponse)
async def reject_loan(
    loan_id: str,
    request: ManualRejectionRequest,
    db: Session = Depends(get_db),
):
    """Reject a loan application (manual review)."""
    try:
        loan_repo = LoanApplicationRepository(db)
        db_loan = loan_repo.get_by_loan_id(loan_id)

        if not db_loan:
            logger.warning(f"Loan not found: {loan_id}")
            raise HTTPException(status_code=404, detail="Loan application not found")

        db_loan.status = LoanStatusEnum.REJECTED
        db_loan.decision_timestamp = datetime.utcnow()
        db.commit()

        audit_repo = AuditLogRepository(db)
        audit_repo.log_action(
            "MANUAL_REJECTION",
            loan_id=db_loan.id,
            details=f"Manual rejection by human reviewer. Reason: {request.reason}",
        )

        logger.info(f"Loan manually rejected: {loan_id}")
        return LoanApplicationResponse.model_validate(db_loan)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error rejecting loan: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")
