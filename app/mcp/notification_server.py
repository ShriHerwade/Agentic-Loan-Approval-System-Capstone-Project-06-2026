"""MCP server for notifications and audit logging."""

from typing import Any, Dict, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.database.repositories import AuditLogRepository, AgentExecutionRepository
import logging

logger = logging.getLogger(__name__)


class NotificationMCPServer:
    """MCP server for notifications and logging."""

    def __init__(self):
        """Initialize server."""
        self.db: Optional[Session] = None

    def get_db(self) -> Session:
        """Get database session."""
        if self.db is None:
            self.db = SessionLocal()
        return self.db

    def close(self):
        """Close database connection."""
        if self.db:
            self.db.close()
            self.db = None

    def log_agent_execution(
        self,
        loan_id: int,
        agent_name: str,
        status: str,
        result: Optional[Dict[str, Any]] = None,
        error: Optional[str] = None,
        duration_seconds: Optional[float] = None,
    ) -> Dict[str, Any]:
        """Log agent execution.

        Args:
            loan_id: Loan application ID
            agent_name: Name of the agent
            status: Execution status
            result: Agent result
            error: Error message if failed
            duration_seconds: Execution duration

        Returns:
            Created log entry
        """
        try:
            repo = AgentExecutionRepository(self.get_db())

            execution_data = {
                "loan_id": loan_id,
                "agent_name": agent_name,
                "status": status,
                "error": error,
                "duration_seconds": duration_seconds,
            }

            if result:
                import json
                execution_data["result"] = json.dumps(result)

            db_execution = repo.create(execution_data)
            self.get_db().commit()

            logger.info(f"Logged execution for agent {agent_name}: {status}")

            return {
                "id": db_execution.id,
                "agent_name": agent_name,
                "status": status,
                "duration_seconds": duration_seconds,
            }

        except Exception as e:
            logger.error(f"Error logging agent execution: {e}")
            return {"error": str(e)}

    def log_decision(
        self,
        loan_id: int,
        decision: str,
        risk_score: float,
        confidence: float,
        details: str = "",
    ) -> Dict[str, Any]:
        """Log a decision event.

        Args:
            loan_id: Loan application ID
            decision: Decision made
            risk_score: Risk score
            confidence: Confidence level
            details: Additional details

        Returns:
            Logged event
        """
        try:
            repo = AuditLogRepository(self.get_db())

            audit_data = {
                "loan_id": loan_id,
                "action": f"DECISION_{decision.upper()}",
                "details": f"Risk Score: {risk_score:.2f}, Confidence: {confidence:.2f}. {details}",
                "actor": "system",
            }

            db_log = repo.create(audit_data)
            self.get_db().commit()

            logger.info(f"Logged decision for loan {loan_id}: {decision}")

            return {
                "id": db_log.id,
                "action": audit_data["action"],
                "created_at": db_log.created_at.isoformat(),
            }

        except Exception as e:
            logger.error(f"Error logging decision: {e}")
            return {"error": str(e)}

    def send_notification(
        self, loan_id: int, notification_type: str, message: str
    ) -> Dict[str, Any]:
        """Send notification (placeholder for external service).

        Args:
            loan_id: Loan application ID
            notification_type: Type of notification
            message: Notification message

        Returns:
            Notification result
        """
        try:
            logger.info(f"Notification (Loan {loan_id}, Type: {notification_type}): {message}")

            return {
                "status": "sent",
                "type": notification_type,
                "message": message,
                "timestamp": datetime.utcnow().isoformat(),
            }

        except Exception as e:
            logger.error(f"Error sending notification: {e}")
            return {"error": str(e)}

    def update_status(self, loan_id: int, status: str) -> Dict[str, Any]:
        """Update loan status.

        Args:
            loan_id: Loan application ID
            status: New status

        Returns:
            Update result
        """
        try:
            repo = AuditLogRepository(self.get_db())

            audit_data = {
                "loan_id": loan_id,
                "action": f"STATUS_CHANGE",
                "details": f"Status changed to: {status}",
                "actor": "system",
            }

            db_log = repo.create(audit_data)
            self.get_db().commit()

            logger.info(f"Updated status for loan {loan_id} to {status}")

            return {"status": status, "timestamp": datetime.utcnow().isoformat()}

        except Exception as e:
            logger.error(f"Error updating status: {e}")
            return {"error": str(e)}
