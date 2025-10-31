"""Pydantic schemas for upload operations."""

from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, List
from datetime import datetime


class UploadResponse(BaseModel):
    """Schema for upload response."""
    url: str
    filename: str
    content_type: str
    size: int


class MediaDisplayBase(BaseModel):
    """Base schema for media display scheduling."""
    title: str = Field(..., min_length=1, max_length=255)
    media_url: str
    media_type: str = Field(..., pattern="^(image|video|pdf)$")
    display_duration: Optional[int] = Field(None, description="Duration in seconds for display")
    start_datetime: Optional[datetime] = None
    end_datetime: Optional[datetime] = None
    target_kiosks: Optional[List[str]] = Field(None, description="List of kiosk IDs to display on")
    priority: int = Field(default=5, ge=1, le=10)
    is_active: bool = True


class MediaDisplayCreate(MediaDisplayBase):
    """Schema for creating media display entry."""
    uploaded_by: str


class MediaDisplayUpdate(BaseModel):
    """Schema for updating media display entry."""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    display_duration: Optional[int] = None
    start_datetime: Optional[datetime] = None
    end_datetime: Optional[datetime] = None
    target_kiosks: Optional[List[str]] = None
    priority: Optional[int] = Field(None, ge=1, le=10)
    is_active: Optional[bool] = None


class MediaDisplayResponse(MediaDisplayBase):
    """Schema for media display response."""
    id: int
    uploaded_by: str
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True
