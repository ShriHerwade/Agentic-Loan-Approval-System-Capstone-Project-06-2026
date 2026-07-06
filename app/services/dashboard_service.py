"""Dashboard statistics service."""

from typing import Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database.repositories import LoanApplicationRepository
from app.database.models import LoanApplication, LoanStatusEnum
import logging

logger = logging.getLogger(__name__)


class DashboardService:
    """Service for dashboard statistics."""

    def __init__(self, db: Session):
        """Initialize service.

        Args:
            db: Database session
        """
        self.db = db
        self.loan_repo = LoanApplicationRepository(db)

    def get_statistics(self) -> Dict[str, Any]:
        """Get dashboard statistics.

        Returns:
            Dashboard stats
        """
        try:
            total = self.loan_repo.db.query(self.loan_repo.model).count()
            approved = self.loan_repo.get_approved_count()
            rejected = self.loan_repo.get_rejected_count()
            manual_review = self.loan_repo.get_manual_review_count()
            pending = self.loan_repo.get_pending_count()

            # Calculate average risk score
            loans = self.loan_repo.get_all(skip=0, limit=10000)
            risk_scores = [l.risk_score for l in loans if l.risk_score is not None]
            avg_risk = sum(risk_scores) / len(risk_scores) if risk_scores else None

            # Calculate rates
            approval_rate = (approved / total * 100) if total > 0 else None
            rejection_rate = (rejected / total * 100) if total > 0 else None
            approval_efficiency = (
                approved / (approved + rejected) * 100 if (approved + rejected) > 0 else None
            )

            return {
                "total_applications": total,
                "approved": approved,
                "rejected": rejected,
                "manual_review": manual_review,
                "pending": pending,
                "average_risk_score": avg_risk,
                "approval_rate": approval_rate,
                "rejection_rate": rejection_rate,
                "approval_efficiency": approval_efficiency,
            }

        except Exception as e:
            logger.error(f"Error getting dashboard statistics: {e}")
            return {"error": str(e)}

    def get_recent_applications(self, limit: int = 10) -> Dict[str, Any]:
        """Get recent applications.

        Args:
            limit: Number of applications to return

        Returns:
            Recent applications
        """
        try:
            loans = self.loan_repo.get_recent(limit=limit)

            applications = []
            for loan in loans:
                applications.append(
                    {
                        "loan_id": loan.loan_id,
                        "applicant_name": loan.applicant.name,
                        "loan_amount": loan.loan_amount,
                        "status": loan.status.value,
                        "risk_score": loan.risk_score,
                        "confidence": loan.confidence,
                        "application_timestamp": loan.application_timestamp.isoformat(),
                        "decision_timestamp": (
                            loan.decision_timestamp.isoformat()
                            if loan.decision_timestamp
                            else None
                        ),
                    }
                )

            return {"applications": applications}

        except Exception as e:
            logger.error(f"Error getting recent applications: {e}")
            return {"error": str(e)}

    def get_applications_by_status(
        self, status: str, skip: int = 0, limit: int = 100
    ) -> Dict[str, Any]:
        """Get applications by status.

        Args:
            status: Status filter
            skip: Offset
            limit: Limit

        Returns:
            Filtered applications
        """
        try:
            status_enum = LoanStatusEnum(status)
            loans = self.loan_repo.get_by_status(status_enum, skip=skip, limit=limit)

            applications = []
            for loan in loans:
                applications.append(
                    {
                        "loan_id": loan.loan_id,
                        "applicant_name": loan.applicant.name,
                        "loan_amount": loan.loan_amount,
                        "status": loan.status.value,
                        "risk_score": loan.risk_score,
                        "application_timestamp": loan.application_timestamp.isoformat(),
                    }
                )

            return {"applications": applications, "total": len(applications)}

        except Exception as e:
            logger.error(f"Error getting applications by status: {e}")
            return {"error": str(e)}

    def get_risk_distribution(self) -> Dict[str, Any]:
        """Get distribution of risk scores.

        Returns:
            Risk distribution
        """
        try:
            loans = self.loan_repo.get_all(skip=0, limit=10000)
            risk_scores = [l.risk_score for l in loans if l.risk_score is not None]

            if not risk_scores:
                return {"distribution": {}, "statistics": {}}

            # Categorize risks
            low_risk = sum(1 for r in risk_scores if r <= 33)
            medium_risk = sum(1 for r in risk_scores if 33 < r <= 66)
            high_risk = sum(1 for r in risk_scores if r > 66)

            return {
                "distribution": {
                    "low_risk": low_risk,
                    "medium_risk": medium_risk,
                    "high_risk": high_risk,
                },
                "statistics": {
                    "min": min(risk_scores),
                    "max": max(risk_scores),
                    "average": sum(risk_scores) / len(risk_scores),
                },
            }

        except Exception as e:
            logger.error(f"Error getting risk distribution: {e}")
            return {"error": str(e)}
