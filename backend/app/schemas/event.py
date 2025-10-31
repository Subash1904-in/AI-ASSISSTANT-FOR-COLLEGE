"""Pydantic schemas for events."""

from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, List
from datetime import datetime


class EventBase(BaseModel):
    """Base schema for event."""
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    event_type: Optional[str] = Field(None, max_length=50)
    start_datetime: datetime
    end_datetime: datetime
    venue: Optional[str] = Field(None, max_length=255)
    building: Optional[str] = Field(None, max_length=100)
    room: Optional[str] = Field(None, max_length=50)
    poster_url: Optional[str] = None
    banner_url: Optional[str] = None
    attachments: Optional[List[str]] = None
    registration_required: bool = False
    registration_link: Optional[str] = None
    max_participants: Optional[int] = None
    organizer_name: Optional[str] = Field(None, max_length=255)
    organizer_email: Optional[str] = Field(None, max_length=255)
    organizer_phone: Optional[str] = Field(None, max_length=50)
    department: Optional[str] = Field(None, max_length=100)
    priority: int = Field(default=5, ge=1, le=10)
    target_audience: Optional[List[str]] = None


class EventCreate(EventBase):
    """Schema for creating event."""
    created_by: str


class EventUpdate(BaseModel):
    """Schema for updating event (all fields optional)."""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    event_type: Optional[str] = Field(None, max_length=50)
    start_datetime: Optional[datetime] = None
    end_datetime: Optional[datetime] = None
    venue: Optional[str] = Field(None, max_length=255)
    building: Optional[str] = Field(None, max_length=100)
    room: Optional[str] = Field(None, max_length=50)
    poster_url: Optional[str] = None
    banner_url: Optional[str] = None
    attachments: Optional[List[str]] = None
    registration_required: Optional[bool] = None
    registration_link: Optional[str] = None
    max_participants: Optional[int] = None
    organizer_name: Optional[str] = Field(None, max_length=255)
    organizer_email: Optional[str] = Field(None, max_length=255)
    organizer_phone: Optional[str] = Field(None, max_length=50)
    department: Optional[str] = Field(None, max_length=100)
    is_featured: Optional[bool] = None
    priority: Optional[int] = Field(None, ge=1, le=10)
    target_audience: Optional[List[str]] = None


class EventResponse(EventBase):
    """Schema for event response."""
    id: int
    is_published: bool
    is_featured: bool
    created_by: Optional[str]
    approved_by: Optional[str]
    approved_at: Optional[datetime]
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True


class EventListResponse(BaseModel):
    """Schema for paginated event list."""
    total: int
    items: List[EventResponse]
    skip: int
    limit: int
