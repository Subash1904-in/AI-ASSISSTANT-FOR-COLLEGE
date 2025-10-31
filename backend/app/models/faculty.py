"""
Faculty model.
"""

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.core.database import Base


class Faculty(Base):
    """Faculty member model."""
    
    __tablename__ = "faculty"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    employee_id = Column(String(50), unique=True, nullable=False)
    designation = Column(String(100), nullable=True)
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=False)
    email = Column(String(255), unique=True, nullable=True)
    phone = Column(String(50), nullable=True)
    office = Column(String(100), nullable=True)
    office_hours = Column(String(255), nullable=True)
    profile_url = Column(Text, nullable=True)
    photo_url = Column(Text, nullable=True)
    specialization = Column(Text, nullable=True)
    bio = Column(Text, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    department = relationship("Department", back_populates="faculty")
    timetables = relationship("Timetable", back_populates="faculty")

    def __repr__(self):
        return f"<Faculty {self.name}>"
