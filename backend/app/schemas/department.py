"""Pydantic schemas for departments."""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class DepartmentBase(BaseModel):
    """Base schema for department."""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    building: Optional[str] = Field(None, max_length=100)
    floor: Optional[str] = Field(None, max_length=50)
    contact_email: Optional[str] = Field(None, max_length=255)
    contact_phone: Optional[str] = Field(None, max_length=50)
    head_name: Optional[str] = Field(None, max_length=255)
    head_email: Optional[str] = Field(None, max_length=255)


class DepartmentCreate(DepartmentBase):
    """Schema for creating department."""
    pass


class DepartmentUpdate(BaseModel):
    """Schema for updating department (all fields optional)."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    building: Optional[str] = Field(None, max_length=100)
    floor: Optional[str] = Field(None, max_length=50)
    contact_email: Optional[str] = Field(None, max_length=255)
    contact_phone: Optional[str] = Field(None, max_length=50)
    head_name: Optional[str] = Field(None, max_length=255)
    head_email: Optional[str] = Field(None, max_length=255)


class DepartmentResponse(DepartmentBase):
    """Schema for department response."""
    id: int
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True


class DepartmentListResponse(BaseModel):
    """Schema for department list."""
    total: int
    items: List[DepartmentResponse]
