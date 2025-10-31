"""
Kiosk model for tracking registered kiosks.
"""

from sqlalchemy import Column, Integer, String, Boolean, DateTime, JSON, Text
from sqlalchemy.sql import func

from app.core.database import Base


class Kiosk(Base):
    """Kiosk device model."""
    
    __tablename__ = "kiosks"

    id = Column(Integer, primary_key=True, index=True)
    kiosk_id = Column(String(100), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    location = Column(String(255), nullable=False)
    building = Column(String(100), nullable=True)
    floor = Column(Integer, nullable=True)
    
    # Device info
    api_key = Column(String(255), unique=True, nullable=False)
    device_type = Column(String(50), nullable=True)  # raspberry-pi, nuc, etc.
    hardware_spec = Column(JSON, nullable=True)
    
    # Configuration
    config = Column(JSON, nullable=True)  # Custom kiosk settings
    display_settings = Column(JSON, nullable=True)
    features_enabled = Column(JSON, nullable=True)  # List of enabled features
    
    # Status
    is_active = Column(Boolean, default=True)
    is_online = Column(Boolean, default=False)
    last_heartbeat = Column(DateTime(timezone=True), nullable=True)
    last_sync = Column(DateTime(timezone=True), nullable=True)
    
    # Software version
    app_version = Column(String(50), nullable=True)
    os_version = Column(String(100), nullable=True)
    
    # Maintenance
    maintenance_mode = Column(Boolean, default=False)
    maintenance_message = Column(Text, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    installed_at = Column(DateTime(timezone=True), nullable=True)

    def __repr__(self):
        return f"<Kiosk {self.kiosk_id} - {self.location}>"
