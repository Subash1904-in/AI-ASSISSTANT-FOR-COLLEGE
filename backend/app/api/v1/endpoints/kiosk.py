"""Kiosk configuration and management endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status, Header
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime
import logging

router = APIRouter()
logger = logging.getLogger(__name__)


class KioskConfig(BaseModel):
    """Kiosk configuration response."""
    kiosk_id: str
    location: str
    posters: List[Dict[str, Any]]
    events: List[Dict[str, Any]]
    timetable: List[Dict[str, Any]]
    settings: Dict[str, Any]
    last_updated: datetime


class HeartbeatRequest(BaseModel):
    """Kiosk heartbeat/status update."""
    kiosk_id: str
    status: str
    app_version: str
    cpu_usage: Optional[float] = None
    memory_usage: Optional[float] = None
    disk_usage: Optional[float] = None


@router.get("/config")
async def get_kiosk_config(
    kiosk_id: str,
    x_api_key: Optional[str] = Header(None),
):
    """
    Get configuration for a specific kiosk.
    Returns posters, events, timetables, and settings.
    """
    # TODO: Verify API key
    # TODO: Fetch from database
    
    return {
        "kiosk_id": kiosk_id,
        "location": "Main Entrance",
        "posters": [
            {
                "id": "poster_001",
                "title": "AI Hackathon 2025",
                "url": "https://example.com/posters/hackathon.jpg",
                "start_datetime": "2025-11-01T00:00:00",
                "end_datetime": "2025-11-30T23:59:59",
                "priority": 10,
            }
        ],
        "events": [
            {
                "id": "event_001",
                "title": "Tech Fest 2025",
                "start": "2025-11-15T09:00:00",
                "end": "2025-11-16T18:00:00",
                "venue": "Main Auditorium",
            }
        ],
        "timetable": [],
        "settings": {
            "idle_timeout": 30,
            "poster_rotation": 10,
            "language": "en_IN",
            "theme": "light",
        },
        "last_updated": datetime.utcnow(),
    }


@router.post("/heartbeat")
async def kiosk_heartbeat(
    heartbeat: HeartbeatRequest,
    x_api_key: Optional[str] = Header(None),
):
    """
    Receive heartbeat/status update from kiosk.
    Updates last_heartbeat timestamp and health metrics.
    """
    # TODO: Verify API key
    # TODO: Update database
    
    logger.info(f"Heartbeat from kiosk {heartbeat.kiosk_id}: {heartbeat.status}")
    
    return {
        "status": "ok",
        "timestamp": datetime.utcnow(),
        "update_available": False,
    }


@router.post("/sync")
async def sync_kiosk(
    kiosk_id: str,
    x_api_key: Optional[str] = Header(None),
):
    """
    Force sync kiosk configuration.
    Triggers immediate update of all content.
    """
    # TODO: Implement sync logic
    
    return {
        "status": "synced",
        "timestamp": datetime.utcnow(),
    }
