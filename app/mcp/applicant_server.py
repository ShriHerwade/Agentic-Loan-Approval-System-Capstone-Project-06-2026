"""MCP server for applicant data access."""

import json
from typing import Any, Dict, Optional
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.database.repositories import ApplicantRepository
import logging

logger = logging.getLogger(__name__)


class ApplicantMCPServer:
    """MCP server for applicant database operations."""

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

    def get_applicant(self, applicant_id: str) -> Dict[str, Any]:
        """Get applicant information.

        Args:
            applicant_id: Applicant ID

        Returns:
            Applicant data
        """
        try:
            repo = ApplicantRepository(self.get_db())
            applicant = repo.get_by_applicant_id(applicant_id)

            if not applicant:
                return {"error": f"Applicant not found: {applicant_id}"}

            return {
                "id": applicant.id,
                "applicant_id": applicant.applicant_id,
                "name": applicant.name,
                "age": applicant.age,
                "pan": applicant.pan,
                "aadhar": applicant.aadhar,
                "location": applicant.location,
                "status": applicant.status.value,
            }

        except Exception as e:
            logger.error(f"Error getting applicant: {e}")
            return {"error": str(e)}

    def verify_identity(self, pan: str, aadhar: str) -> Dict[str, Any]:
        """Verify applicant identity.

        Args:
            pan: PAN number
            aadhar: Aadhar number

        Returns:
            Verification result
        """
        try:
            repo = ApplicantRepository(self.get_db())
            applicant_by_pan = repo.get_by_pan(pan)
            applicant_by_aadhar = repo.get_by_aadhar(aadhar)

            if not applicant_by_pan or not applicant_by_aadhar:
                return {"verified": False, "reason": "Identity documents not found"}

            if applicant_by_pan.id != applicant_by_aadhar.id:
                return {"verified": False, "reason": "PAN and Aadhar mismatch"}

            return {"verified": True, "applicant_id": applicant_by_pan.applicant_id}

        except Exception as e:
            logger.error(f"Error verifying identity: {e}")
            return {"verified": False, "reason": str(e)}

    def get_credit_history(self, applicant_id: str) -> Dict[str, Any]:
        """Get credit history (placeholder).

        Args:
            applicant_id: Applicant ID

        Returns:
            Credit history summary
        """
        try:
            repo = ApplicantRepository(self.get_db())
            applicant = repo.get_by_applicant_id(applicant_id)

            if not applicant:
                return {"error": f"Applicant not found: {applicant_id}"}

            return {
                "applicant_id": applicant_id,
                "total_inquiries": 0,
                "delinquencies": 0,
                "active_accounts": 0,
                "years_active": 0,
            }

        except Exception as e:
            logger.error(f"Error getting credit history: {e}")
            return {"error": str(e)}
