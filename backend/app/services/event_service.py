"""
Event service - business logic for event operations.
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_
from datetime import datetime, timedelta
import logging

from app.models.event import Event

logger = logging.getLogger(__name__)


class EventService:
    """Service for event-related operations."""

    @staticmethod
    async def get_all(
        db: AsyncSession,
        skip: int = 0,
        limit: int = 100,
        published_only: bool = True,
        upcoming_only: bool = False,
        event_type: Optional[str] = None,
    ) -> List[Event]:
        """Get all events with optional filtering."""
        query = select(Event)

        # Filter published events
        if published_only:
            query = query.filter(Event.is_published == True)

        # Filter upcoming events
        if upcoming_only:
            now = datetime.utcnow()
            query = query.filter(Event.end_datetime >= now)

        # Filter by event type
        if event_type:
            query = query.filter(Event.event_type == event_type)

        # Order by start date (upcoming first)
        query = query.order_by(Event.start_datetime.asc())
        query = query.offset(skip).limit(limit)

        result = await db.execute(query)
        return result.scalars().all()

    @staticmethod
    async def get_by_id(db: AsyncSession, event_id: int) -> Optional[Event]:
        """Get event by ID."""
        query = select(Event).filter(Event.id == event_id)
        result = await db.execute(query)
        return result.scalar_one_or_none()

    @staticmethod
    async def get_by_date_range(
        db: AsyncSession,
        start_date: datetime,
        end_date: datetime,
        published_only: bool = True,
    ) -> List[Event]:
        """Get events within a date range."""
        query = select(Event).filter(
            and_(
                Event.start_datetime <= end_date,
                Event.end_datetime >= start_date,
            )
        )

        if published_only:
            query = query.filter(Event.is_published == True)

        query = query.order_by(Event.start_datetime.asc())
        result = await db.execute(query)
        return result.scalars().all()

    @staticmethod
    async def create(db: AsyncSession, event_data: Dict[str, Any]) -> Event:
        """Create a new event."""
        event = Event(**event_data)
        db.add(event)
        await db.commit()
        await db.refresh(event)
        logger.info(f"Created event: {event.title} (ID: {event.id})")
        return event

    @staticmethod
    async def update(
        db: AsyncSession,
        event_id: int,
        event_data: Dict[str, Any],
    ) -> Optional[Event]:
        """Update event information."""
        event = await EventService.get_by_id(db, event_id)
        if not event:
            return None

        for key, value in event_data.items():
            if hasattr(event, key) and value is not None:
                setattr(event, key, value)

        await db.commit()
        await db.refresh(event)
        logger.info(f"Updated event: {event.title} (ID: {event.id})")
        return event

    @staticmethod
    async def delete(db: AsyncSession, event_id: int) -> bool:
        """Delete event."""
        event = await EventService.get_by_id(db, event_id)
        if not event:
            return False

        await db.delete(event)
        await db.commit()
        logger.info(f"Deleted event: {event.title} (ID: {event.id})")
        return True

    @staticmethod
    async def publish(
        db: AsyncSession,
        event_id: int,
        approved_by: str,
    ) -> Optional[Event]:
        """Publish an event (approval workflow)."""
        event = await EventService.get_by_id(db, event_id)
        if not event:
            return None

        event.is_published = True
        event.approved_by = approved_by
        event.approved_at = datetime.utcnow()

        await db.commit()
        await db.refresh(event)
        logger.info(f"Published event: {event.title} by {approved_by}")
        return event

    @staticmethod
    async def unpublish(db: AsyncSession, event_id: int) -> Optional[Event]:
        """Unpublish an event."""
        event = await EventService.get_by_id(db, event_id)
        if not event:
            return None

        event.is_published = False

        await db.commit()
        await db.refresh(event)
        logger.info(f"Unpublished event: {event.title}")
        return event

    @staticmethod
    async def get_featured(
        db: AsyncSession,
        limit: int = 5,
    ) -> List[Event]:
        """Get featured events."""
        query = (
            select(Event)
            .filter(
                and_(
                    Event.is_published == True,
                    Event.is_featured == True,
                    Event.end_datetime >= datetime.utcnow(),
                )
            )
            .order_by(Event.priority.desc(), Event.start_datetime.asc())
            .limit(limit)
        )

        result = await db.execute(query)
        return result.scalars().all()


# Global instance
event_service = EventService()
