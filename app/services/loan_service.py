"""Loan application orchestration service."""

from typing import Dict, Any
from sqlalchemy.orm import Session
from app.database.repositories import (
    LoanApplicationRepository,
    DecisionHistoryRepository,
    AuditLogRepository,
    AgentExecutionRepository,
)
from app.langgraph import get_loan_approval_graph
from app.database.models import LoanStatusEnum
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class LoanService:
    """Service for processing loan applications."""

    def __init__(self, db: Session):
        """Initialize service.

        Args:
            db: Database session
        """
        self.db = db
        self.loan_repo = LoanApplicationRepository(db)
        self.decision_repo = DecisionHistoryRepository(db)
        self.audit_repo = AuditLogRepository(db)
        self.agent_repo = AgentExecutionRepository(db)
        self.graph = get_loan_approval_graph()

    def process_application(self, loan_id: str) -> Dict[str, Any]:
        """Process a loan application through the workflow.

        Args:
            loan_id: Loan application ID

        Returns:
            Processing result
        """
        try:
            logger.info(f"Processing loan application: {loan_id}")

            # Get loan application
            db_loan = self.loan_repo.get_by_loan_id(loan_id)
            if not db_loan:
                logger.error(f"Loan not found: {loan_id}")
                return {"error": "Loan application not found"}

            # Prepare workflow input
            workflow_input = {
                "loan_id": loan_id,
                "applicant_id": db_loan.applicant_id,
                "monthly_income": db_loan.monthly_income,
                "employment_type": db_loan.employment_type.value,
                "credit_score": db_loan.credit_score,
                "existing_liabilities": db_loan.existing_liabilities,
                "loan_amount": db_loan.loan_amount,
                "loan_tenure_months": db_loan.loan_tenure_months,
                "purpose": db_loan.purpose,
            }

            # Execute workflow
            logger.info(f"Starting workflow for {loan_id}")
            result = self.graph.invoke(workflow_input)

            logger.info(f"Workflow completed for {loan_id}: {result.get('final_decision')}")

            # Update loan status
            final_decision = result.get("final_decision", "manual_review")
            status_mapping = {
                "approved": LoanStatusEnum.APPROVED,
                "rejected": LoanStatusEnum.REJECTED,
                "manual_review": LoanStatusEnum.MANUAL_REVIEW,
            }

            db_loan.status = status_mapping.get(final_decision, LoanStatusEnum.MANUAL_REVIEW)
            db_loan.risk_score = result.get("risk_score", 0)
            db_loan.confidence = result.get("confidence", 0)
            db_loan.decision_timestamp = datetime.utcnow()

            self.db.commit()

            # Save decision history
            decision_data = {
                "loan_id": db_loan.id,
                "decision": status_mapping.get(final_decision, LoanStatusEnum.MANUAL_REVIEW),
                "risk_score": result.get("risk_score", 0),
                "confidence": result.get("confidence", 0),
                "applicant_profile_score": result.get("loan_decision", {})
                .get("decision_factors", {})
                .get("credit_score", {})
                .get("risk"),
                "financial_risk_score": result.get("loan_decision", {})
                .get("decision_factors", {})
                .get("debt_to_income", {})
                .get("risk"),
                "decision_factors": str(result.get("loan_decision", {}).get("decision_factors", {})),
                "claude_explanation": result.get("claude_explanation", ""),
            }

            self.decision_repo.create(decision_data)
            self.db.commit()

            # Save agent execution records
            agent_executions = result.get("agent_executions", [])
            for agent_exec in agent_executions:
                agent_data = {
                    "loan_id": db_loan.id,
                    "agent_name": agent_exec.get("agent_name", "Unknown"),
                    "status": agent_exec.get("status", "unknown"),
                    "duration_seconds": agent_exec.get("duration_seconds"),
                    "started_at": agent_exec.get("timestamp"),
                    "completed_at": agent_exec.get("timestamp"),
                }
                try:
                    self.agent_repo.create(agent_data)
                except Exception as e:
                    logger.warning(f"Could not save agent execution: {e}")

            self.db.commit()

            # Log audit entry
            self.audit_repo.log_action(
                f"APPLICATION_PROCESSED",
                loan_id=db_loan.id,
                details=f"Decision: {final_decision}, Risk: {result.get('risk_score'):.2f}",
            )

            return {
                "loan_id": loan_id,
                "status": "processed",
                "decision": final_decision,
                "risk_score": result.get("risk_score"),
                "confidence": result.get("confidence"),
                "explanation": result.get("claude_explanation"),
                "agent_executions": result.get("agent_executions", []),
                "logs": result.get("logs", []),
            }

        except Exception as e:
            logger.error(f"Error processing application {loan_id}: {e}")
            return {"error": str(e)}

    def get_application_status(self, loan_id: str) -> Dict[str, Any]:
        """Get application status.

        Args:
            loan_id: Loan application ID

        Returns:
            Application status
        """
        try:
            db_loan = self.loan_repo.get_by_loan_id(loan_id)

            if not db_loan:
                logger.warning(f"Loan not found: {loan_id}")
                return {"error": "Loan application not found"}

            # Get latest decision
            latest_decision = self.decision_repo.get_latest_by_loan_id(db_loan.id)

            return {
                "loan_id": loan_id,
                "applicant_name": db_loan.applicant.name,
                "status": db_loan.status.value,
                "risk_score": db_loan.risk_score,
                "confidence": db_loan.confidence,
                "decision_timestamp": db_loan.decision_timestamp,
                "explanation": latest_decision.claude_explanation if latest_decision else None,
                "application_timestamp": db_loan.application_timestamp,
            }

        except Exception as e:
            logger.error(f"Error getting application status: {e}")
            return {"error": str(e)}

    def get_all_applications(self, skip: int = 0, limit: int = 100) -> Dict[str, Any]:
        """Get all applications with pagination.

        Args:
            skip: Offset
            limit: Limit

        Returns:
            List of applications
        """
        try:
            loans = self.loan_repo.get_all(skip=skip, limit=limit)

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
            logger.error(f"Error getting applications: {e}")
            return {"error": str(e)}
