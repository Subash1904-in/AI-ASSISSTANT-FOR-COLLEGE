"""
Timetable service - business logic for timetable operations.
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
import logging

from app.models.timetable import Timetable

logger = logging.getLogger(__name__)


class TimetableService:
    """Service for timetable-related operations."""

    @staticmethod
    async def get_all(
        db: AsyncSession,
        skip: int = 0,
        limit: int = 100,
        department_id: Optional[int] = None,
        day: Optional[str] = None,
        room: Optional[str] = None,
    ) -> List[Timetable]:
        """Get all timetable entries with optional filtering."""
        query = select(Timetable)

        # Build filters
        filters = []
        if department_id:
            filters.append(Timetable.department_id == department_id)
        if day:
            filters.append(Timetable.day_of_week == day)
        if room:
            filters.append(Timetable.room == room)

        if filters:
            query = query.filter(and_(*filters))

        # Order by day and time
        query = query.order_by(
            Timetable.day_of_week,
            Timetable.start_time,
        ).offset(skip).limit(limit)

        result = await db.execute(query)
        return result.scalars().all()

    @staticmethod
    async def get_by_id(db: AsyncSession, timetable_id: int) -> Optional[Timetable]:
        """Get timetable entry by ID."""
        query = select(Timetable).filter(Timetable.id == timetable_id)
        result = await db.execute(query)
        return result.scalar_one_or_none()

    @staticmethod
    async def get_by_faculty(
        db: AsyncSession,
        faculty_id: int,
    ) -> List[Timetable]:
        """Get all timetable entries for a specific faculty member."""
        query = (
            select(Timetable)
            .filter(Timetable.faculty_id == faculty_id)
            .order_by(Timetable.day_of_week, Timetable.start_time)
        )
        result = await db.execute(query)
        return result.scalars().all()

    @staticmethod
    async def get_by_department_and_day(
        db: AsyncSession,
        department_id: int,
        day: str,
    ) -> List[Timetable]:
        """Get timetable for a specific department on a specific day."""
        query = (
            select(Timetable)
            .filter(
                and_(
                    Timetable.department_id == department_id,
                    Timetable.day_of_week == day,
                )
            )
            .order_by(Timetable.start_time)
        )
        result = await db.execute(query)
        return result.scalars().all()

    @staticmethod
    async def create(db: AsyncSession, timetable_data: Dict[str, Any]) -> Timetable:
        """Create a new timetable entry."""
        timetable = Timetable(**timetable_data)
        db.add(timetable)
        await db.commit()
        await db.refresh(timetable)
        logger.info(
            f"Created timetable: {timetable.subject} on {timetable.day_of_week}"
        )
        return timetable

    @staticmethod
    async def create_bulk(
        db: AsyncSession,
        timetable_list: List[Dict[str, Any]],
    ) -> List[Timetable]:
        """Create multiple timetable entries in bulk (for CSV import)."""
        timetables = [Timetable(**data) for data in timetable_list]
        db.add_all(timetables)
        await db.commit()
        
        for tt in timetables:
            await db.refresh(tt)
        
        logger.info(f"Bulk created {len(timetables)} timetable entries")
        return timetables

    @staticmethod
    async def update(
        db: AsyncSession,
        timetable_id: int,
        timetable_data: Dict[str, Any],
    ) -> Optional[Timetable]:
        """Update timetable entry."""
        timetable = await TimetableService.get_by_id(db, timetable_id)
        if not timetable:
            return None

        for key, value in timetable_data.items():
            if hasattr(timetable, key) and value is not None:
                setattr(timetable, key, value)

        await db.commit()
        await db.refresh(timetable)
        logger.info(f"Updated timetable entry ID: {timetable.id}")
        return timetable

    @staticmethod
    async def delete(db: AsyncSession, timetable_id: int) -> bool:
        """Delete timetable entry."""
        timetable = await TimetableService.get_by_id(db, timetable_id)
        if not timetable:
            return False

        await db.delete(timetable)
        await db.commit()
        logger.info(f"Deleted timetable entry ID: {timetable_id}")
        return True

    @staticmethod
    async def delete_by_department(
        db: AsyncSession,
        department_id: int,
    ) -> int:
        """Delete all timetable entries for a department (for re-import)."""
        query = select(Timetable).filter(Timetable.department_id == department_id)
        result = await db.execute(query)
        entries = result.scalars().all()
        
        count = len(entries)
        for entry in entries:
            await db.delete(entry)
        
        await db.commit()
        logger.info(f"Deleted {count} timetable entries for department {department_id}")
        return count


# Global instance
timetable_service = TimetableService()
