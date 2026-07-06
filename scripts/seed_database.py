"""Database seeding script to populate sample data."""

import sys
import os
from datetime import datetime, timedelta

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal, create_all_tables
from app.database.models import (
    Applicant,
    LoanApplication,
    LoanStatusEnum,
    EmploymentTypeEnum,
)
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def seed_database():
    """Seed database with sample data."""
    try:
        # Create tables
        logger.info("Creating database tables...")
        create_all_tables()

        db = SessionLocal()

        # Check if data already exists
        existing_count = db.query(Applicant).count()
        if existing_count > 0:
            logger.info(f"Database already has {existing_count} applicants. Skipping seed.")
            db.close()
            return

        logger.info("Seeding database with sample data...")

        # Sample Applicant 1 - High credit, Salaried (Should be APPROVED)
        applicant1 = Applicant(
            applicant_id="APP-001",
            name="Rajesh Kumar",
            age=35,
            pan="ABCDE1234F",
            aadhar="123456789012",
            location="Mumbai",
            status="active",
        )
        db.add(applicant1)
        db.flush()

        loan1 = LoanApplication(
            loan_id="LOAN-2026-001",
            applicant_id=applicant1.id,
            monthly_income=8000.0,
            employment_type=EmploymentTypeEnum.SALARIED,
            credit_score=800,
            existing_liabilities=500.0,
            loan_amount=50000.0,
            loan_tenure_months=60,
            purpose="Home Purchase",
            status=LoanStatusEnum.PENDING,
            application_timestamp=datetime.utcnow() - timedelta(days=1),
        )
        db.add(loan1)

        # Sample Applicant 2 - Low credit, Self-employed (Should be REJECTED)
        applicant2 = Applicant(
            applicant_id="APP-002",
            name="Priya Sharma",
            age=28,
            pan="BCDEF2345G",
            aadhar="234567890123",
            location="Bangalore",
            status="active",
        )
        db.add(applicant2)
        db.flush()

        loan2 = LoanApplication(
            loan_id="LOAN-2026-002",
            applicant_id=applicant2.id,
            monthly_income=2000.0,
            employment_type=EmploymentTypeEnum.SELF_EMPLOYED,
            credit_score=420,
            existing_liabilities=3000.0,
            loan_amount=100000.0,
            loan_tenure_months=120,
            purpose="Business Expansion",
            status=LoanStatusEnum.PENDING,
            application_timestamp=datetime.utcnow() - timedelta(days=2),
        )
        db.add(loan2)

        # Sample Applicant 3 - Average credit, Salaried (Should be MANUAL REVIEW)
        applicant3 = Applicant(
            applicant_id="APP-003",
            name="Amit Patel",
            age=42,
            pan="CDEFG3456H",
            aadhar="345678901234",
            location="Delhi",
            status="active",
        )
        db.add(applicant3)
        db.flush()

        loan3 = LoanApplication(
            loan_id="LOAN-2026-003",
            applicant_id=applicant3.id,
            monthly_income=5000.0,
            employment_type=EmploymentTypeEnum.SALARIED,
            credit_score=680,
            existing_liabilities=1500.0,
            loan_amount=60000.0,
            loan_tenure_months=84,
            purpose="Vehicle Purchase",
            status=LoanStatusEnum.PENDING,
            application_timestamp=datetime.utcnow() - timedelta(days=3),
        )
        db.add(loan3)

        # Sample Applicant 4 - Government employee (Should be APPROVED)
        applicant4 = Applicant(
            applicant_id="APP-004",
            name="Sunita Das",
            age=38,
            pan="DEFGH4567I",
            aadhar="456789012345",
            location="Hyderabad",
            status="active",
        )
        db.add(applicant4)
        db.flush()

        loan4 = LoanApplication(
            loan_id="LOAN-2026-004",
            applicant_id=applicant4.id,
            monthly_income=6500.0,
            employment_type=EmploymentTypeEnum.GOVERNMENT,
            credit_score=750,
            existing_liabilities=800.0,
            loan_amount=45000.0,
            loan_tenure_months=60,
            purpose="Home Renovation",
            status=LoanStatusEnum.PENDING,
            application_timestamp=datetime.utcnow() - timedelta(days=4),
        )
        db.add(loan4)

        # Sample Applicant 5 - Business owner (Should be MANUAL REVIEW)
        applicant5 = Applicant(
            applicant_id="APP-005",
            name="Vikram Singh",
            age=45,
            pan="EFGHI5678J",
            aadhar="567890123456",
            location="Pune",
            status="active",
        )
        db.add(applicant5)
        db.flush()

        loan5 = LoanApplication(
            loan_id="LOAN-2026-005",
            applicant_id=applicant5.id,
            monthly_income=7000.0,
            employment_type=EmploymentTypeEnum.BUSINESS,
            credit_score=700,
            existing_liabilities=2000.0,
            loan_amount=75000.0,
            loan_tenure_months=72,
            purpose="Business Loan",
            status=LoanStatusEnum.PENDING,
            application_timestamp=datetime.utcnow() - timedelta(days=5),
        )
        db.add(loan5)

        # Commit all changes
        db.commit()
        logger.info("✓ Database seeding completed successfully!")
        logger.info(f"  - Created 5 sample applicants")
        logger.info(f"  - Created 5 sample loan applications")
        logger.info("\nSample Applications:")
        logger.info("  1. LOAN-2026-001: Rajesh Kumar - Excellent credit, Salaried (Expected: APPROVED)")
        logger.info("  2. LOAN-2026-002: Priya Sharma - Poor credit, Self-employed (Expected: REJECTED)")
        logger.info("  3. LOAN-2026-003: Amit Patel - Average credit, Salaried (Expected: MANUAL REVIEW)")
        logger.info("  4. LOAN-2026-004: Sunita Das - Good credit, Government (Expected: APPROVED)")
        logger.info("  5. LOAN-2026-005: Vikram Singh - Good credit, Business (Expected: MANUAL REVIEW)")
        db.close()

    except Exception as e:
        logger.error(f"Error seeding database: {e}")
        raise


if __name__ == "__main__":
    seed_database()
