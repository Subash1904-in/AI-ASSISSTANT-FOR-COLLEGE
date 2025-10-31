"""
Event model (for SQL database).
Note: Events can also be stored in Firestore for faster real-time updates.
"""

from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, JSON
from sqlalchemy.sql import func

from app.core.database import Base


class Event(Base):
    """Event/announcement model."""
    
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    event_type = Column(String(50), nullable=True)  # seminar, workshop, holiday, etc.
    
    # Event timing
    start_datetime = Column(DateTime(timezone=True), nullable=False)
    end_datetime = Column(DateTime(timezone=True), nullable=False)
    
    # Location
    venue = Column(String(255), nullable=True)
    building = Column(String(100), nullable=True)
    room = Column(String(50), nullable=True)
    
    # Media
    poster_url = Column(Text, nullable=True)
    banner_url = Column(Text, nullable=True)
    attachments = Column(JSON, nullable=True)  # List of file URLs
    
    # Registration
    registration_required = Column(Boolean, default=False)
    registration_link = Column(Text, nullable=True)
    max_participants = Column(Integer, nullable=True)
    
    # Organizer info
    organizer_name = Column(String(255), nullable=True)
    organizer_email = Column(String(255), nullable=True)
    organizer_phone = Column(String(50), nullable=True)
    department = Column(String(100), nullable=True)
    
    # Publishing
    is_published = Column(Boolean, default=False)
    is_featured = Column(Boolean, default=False)
    priority = Column(Integer, default=5)  # 1-10, higher = more important
    target_audience = Column(JSON, nullable=True)  # List of dept codes or "all"
    
    # Metadata
    created_by = Column(String(255), nullable=True)
    approved_by = Column(String(255), nullable=True)
    approved_at = Column(DateTime(timezone=True), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        return f"<Event {self.title}>"
