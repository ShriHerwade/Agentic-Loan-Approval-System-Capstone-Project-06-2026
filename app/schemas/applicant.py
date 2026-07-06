"""Pydantic schemas for Applicant."""

from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field, validator


class ApplicantBase(BaseModel):
    """Base applicant schema."""
    name: str = Field(..., min_length=1, max_length=255)
    age: int = Field(..., ge=18, le=75)
    pan: str = Field(..., min_length=10, max_length=10)
    aadhar: str = Field(..., min_length=12, max_length=12)
    location: str = Field(..., min_length=1, max_length=255)


class ApplicantCreate(ApplicantBase):
    """Schema for creating applicant."""
    applicant_id: str = Field(..., min_length=1, max_length=50)


class ApplicantUpdate(BaseModel):
    """Schema for updating applicant."""
    name: Optional[str] = None
    location: Optional[str] = None


class ApplicantResponse(ApplicantBase):
    """Schema for applicant response."""
    id: int
    applicant_id: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
