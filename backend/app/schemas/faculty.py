"""Pydantic schemas for faculty."""

from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime


class DepartmentBase(BaseModel):
    """Base schema for department (for nested responses)."""
    id: int
    name: str
    code: str

    class Config:
        from_attributes = True


class FacultyBase(BaseModel):
    """Base schema for faculty."""
    name: str = Field(..., min_length=1, max_length=255)
    employee_id: str = Field(..., min_length=1, max_length=50)
    designation: Optional[str] = Field(None, max_length=100)
    department_id: int
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=50)
    office: Optional[str] = Field(None, max_length=100)
    office_hours: Optional[str] = Field(None, max_length=255)
    profile_url: Optional[str] = None
    photo_url: Optional[str] = None
    specialization: Optional[str] = None
    bio: Optional[str] = None


class FacultyCreate(FacultyBase):
    """Schema for creating faculty."""
    pass


class FacultyUpdate(BaseModel):
    """Schema for updating faculty (all fields optional)."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    employee_id: Optional[str] = Field(None, min_length=1, max_length=50)
    designation: Optional[str] = Field(None, max_length=100)
    department_id: Optional[int] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=50)
    office: Optional[str] = Field(None, max_length=100)
    office_hours: Optional[str] = Field(None, max_length=255)
    profile_url: Optional[str] = None
    photo_url: Optional[str] = None
    specialization: Optional[str] = None
    bio: Optional[str] = None


class FacultyResponse(FacultyBase):
    """Schema for faculty response."""
    id: int
    department: Optional[DepartmentBase] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class FacultyListResponse(BaseModel):
    """Schema for paginated faculty list."""
    total: int
    items: list[FacultyResponse]
    skip: int
    limit: int
