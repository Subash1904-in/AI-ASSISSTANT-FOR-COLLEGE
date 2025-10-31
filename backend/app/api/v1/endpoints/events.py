"""Events endpoints - complete CRUD operations."""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from datetime import datetime, timedelta
import logging

from app.core.database import get_db
from app.core.security import require_admin, require_editor, get_current_user
from app.services.event_service import event_service
from app.schemas.event import (
    EventCreate,
    EventUpdate,
    EventResponse,
    EventListResponse,
)

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/", response_model=EventListResponse)
async def get_events(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    upcoming_only: bool = Query(True),
    event_type: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
):
    """
    Get list of events with optional filtering.
    
    - **skip**: Number of records to skip
    - **limit**: Maximum number of records
    - **upcoming_only**: Show only upcoming events
    - **event_type**: Filter by event type (seminar, workshop, etc.)
    """
    events = await event_service.get_all(
        db=db,
        skip=skip,
        limit=limit,
        published_only=True,
        upcoming_only=upcoming_only,
        event_type=event_type,
    )

    return {
        "total": len(events),
        "items": events,
        "skip": skip,
        "limit": limit,
    }


@router.get("/featured", response_model=list[EventResponse])
async def get_featured_events(
    limit: int = Query(5, ge=1, le=20),
    db: AsyncSession = Depends(get_db),
):
    """Get featured events (for kiosk display)."""
    events = await event_service.get_featured(db, limit=limit)
    return events


@router.get("/range")
async def get_events_by_date_range(
    start_date: datetime = Query(...),
    end_date: datetime = Query(...),
    db: AsyncSession = Depends(get_db),
):
    """Get events within a specific date range."""
    events = await event_service.get_by_date_range(
        db=db,
        start_date=start_date,
        end_date=end_date,
        published_only=True,
    )
    
    return {"events": events, "count": len(events)}


@router.get("/{event_id}", response_model=EventResponse)
async def get_event(
    event_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Get specific event details."""
    event = await event_service.get_by_id(db, event_id)
    
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Event with ID {event_id} not found",
        )
    
    return event


@router.post("/", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
async def create_event(
    event_data: EventCreate,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(require_editor),
):
    """
    Create a new event.
    
    Requires: Editor or Admin role
    Note: Events are created as unpublished by default
    """
    # Validate dates
    if event_data.end_datetime <= event_data.start_datetime:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="End datetime must be after start datetime",
        )
    
    event = await event_service.create(db, event_data.model_dump())
    logger.info(f"Event created: {event.title} by user {current_user.get('email')}")
    
    return event


@router.put("/{event_id}", response_model=EventResponse)
async def update_event(
    event_id: int,
    event_data: EventUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(require_editor),
):
    """
    Update event information.
    
    Requires: Editor or Admin role
    """
    event = await event_service.update(
        db,
        event_id,
        event_data.model_dump(exclude_unset=True),
    )
    
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Event with ID {event_id} not found",
        )
    
    logger.info(f"Event updated: {event.title} by user {current_user.get('email')}")
    return event


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_event(
    event_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(require_admin),
):
    """
    Delete an event.
    
    Requires: Admin role
    """
    success = await event_service.delete(db, event_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Event with ID {event_id} not found",
        )
    
    logger.info(f"Event deleted: ID {event_id} by user {current_user.get('email')}")


@router.post("/{event_id}/publish", response_model=EventResponse)
async def publish_event(
    event_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(require_editor),
):
    """
    Publish an event (make it visible to public).
    
    Requires: Editor or Admin role
    """
    event = await event_service.publish(
        db,
        event_id,
        approved_by=current_user.get("email"),
    )
    
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Event with ID {event_id} not found",
        )
    
    logger.info(f"Event published: {event.title} by {current_user.get('email')}")
    return event


@router.post("/{event_id}/unpublish", response_model=EventResponse)
async def unpublish_event(
    event_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(require_editor),
):
    """
    Unpublish an event (hide from public).
    
    Requires: Editor or Admin role
    """
    event = await event_service.unpublish(db, event_id)
    
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Event with ID {event_id} not found",
        )
    
    logger.info(f"Event unpublished: {event.title} by {current_user.get('email')}")
    return event
