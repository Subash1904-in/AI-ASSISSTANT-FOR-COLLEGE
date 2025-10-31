"""Pydantic schemas for timetable."""

from pydantic import BaseModel, Field, validator
from typing import Optional, List
from datetime import time, datetime


class TimetableBase(BaseModel):
    """Base schema for timetable entry."""
    department_id: int
    day_of_week: str = Field(..., pattern="^(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)$")
    start_time: time
    end_time: time
    subject: str = Field(..., min_length=1, max_length=255)
    subject_code: Optional[str] = Field(None, max_length=50)
    faculty_id: Optional[int] = None
    room: Optional[str] = Field(None, max_length=100)
    session_type: Optional[str] = Field(None, max_length=50)  # Lecture, Lab, Tutorial
    semester: Optional[int] = Field(None, ge=1, le=8)
    section: Optional[str] = Field(None, max_length=10)
    batch: Optional[str] = Field(None, max_length=50)

    @validator("end_time")
    def validate_end_time(cls, v, values):
        """Ensure end_time is after start_time."""
        if "start_time" in values and v <= values["start_time"]:
            raise ValueError("end_time must be after start_time")
        return v


class TimetableCreate(TimetableBase):
    """Schema for creating timetable entry."""
    pass


class TimetableUpdate(BaseModel):
    """Schema for updating timetable entry (all fields optional)."""
    department_id: Optional[int] = None
    day_of_week: Optional[str] = Field(None, pattern="^(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)$")
    start_time: Optional[time] = None
    end_time: Optional[time] = None
    subject: Optional[str] = Field(None, min_length=1, max_length=255)
    subject_code: Optional[str] = Field(None, max_length=50)
    faculty_id: Optional[int] = None
    room: Optional[str] = Field(None, max_length=100)
    session_type: Optional[str] = Field(None, max_length=50)
    semester: Optional[int] = Field(None, ge=1, le=8)
    section: Optional[str] = Field(None, max_length=10)
    batch: Optional[str] = Field(None, max_length=50)


class TimetableResponse(TimetableBase):
    """Schema for timetable response."""
    id: int
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True


class TimetableListResponse(BaseModel):
    """Schema for paginated timetable list."""
    total: int
    items: List[TimetableResponse]
    skip: int
    limit: int


class TimetableBulkCreate(BaseModel):
    """Schema for bulk timetable creation."""
    entries: List[TimetableCreate]
    replace_existing: bool = False  # If True, delete existing entries for department first
