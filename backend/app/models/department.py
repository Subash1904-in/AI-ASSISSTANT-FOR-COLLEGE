"""
Department model.
"""

from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.core.database import Base


class Department(Base):
    """Department model."""
    
    __tablename__ = "departments"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), unique=True, nullable=False, index=True)
    code = Column(String(50), unique=True, nullable=False)
    building = Column(String(255), nullable=True)
    floor = Column(Integer, nullable=True)
    description = Column(Text, nullable=True)
    head_of_department = Column(String(255), nullable=True)
    contact_email = Column(String(255), nullable=True)
    contact_phone = Column(String(50), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    faculty = relationship("Faculty", back_populates="department")
    timetables = relationship("Timetable", back_populates="department")

    def __repr__(self):
        return f"<Department {self.name}>"
