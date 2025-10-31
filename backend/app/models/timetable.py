"""
Timetable model.
"""

from sqlalchemy import Column, Integer, String, Date, Time, DateTime, ForeignKey, Text
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.core.database import Base


class Timetable(Base):
    """Timetable/schedule model."""
    
    __tablename__ = "timetable"

    id = Column(Integer, primary_key=True, index=True)
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=False)
    faculty_id = Column(Integer, ForeignKey("faculty.id"), nullable=True)
    
    day_of_week = Column(String(20), nullable=False)  # Monday, Tuesday, etc.
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)
    
    subject_name = Column(String(255), nullable=False)
    subject_code = Column(String(50), nullable=True)
    room_number = Column(String(50), nullable=True)
    building = Column(String(100), nullable=True)
    lecture_type = Column(String(50), nullable=True)  # Lecture, Lab, Tutorial
    batch = Column(String(50), nullable=True)  # Year/Semester/Section
    
    online_link = Column(Text, nullable=True)  # For online classes
    notes = Column(Text, nullable=True)
    
    # Date range for validity
    valid_from = Column(Date, nullable=True)
    valid_until = Column(Date, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    department = relationship("Department", back_populates="timetables")
    faculty = relationship("Faculty", back_populates="timetables")

    def __repr__(self):
        return f"<Timetable {self.subject_name} - {self.day_of_week}>"
