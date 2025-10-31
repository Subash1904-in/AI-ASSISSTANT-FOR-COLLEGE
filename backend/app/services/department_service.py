"""
Department service - business logic for department operations.
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import logging

from app.models.department import Department

logger = logging.getLogger(__name__)


class DepartmentService:
    """Service for department-related operations."""

    @staticmethod
    async def get_all(
        db: AsyncSession,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Department]:
        """Get all departments."""
        query = select(Department).offset(skip).limit(limit).order_by(Department.name)
        result = await db.execute(query)
        return result.scalars().all()

    @staticmethod
    async def get_by_id(db: AsyncSession, department_id: int) -> Optional[Department]:
        """Get department by ID."""
        query = select(Department).filter(Department.id == department_id)
        result = await db.execute(query)
        return result.scalar_one_or_none()

    @staticmethod
    async def get_by_name(db: AsyncSession, name: str) -> Optional[Department]:
        """Get department by exact name."""
        query = select(Department).filter(Department.name == name)
        result = await db.execute(query)
        return result.scalar_one_or_none()

    @staticmethod
    async def create(db: AsyncSession, department_data: Dict[str, Any]) -> Department:
        """Create a new department."""
        # Check if department with same name exists
        existing = await DepartmentService.get_by_name(db, department_data['name'])
        if existing:
            raise ValueError(f"Department with name '{department_data['name']}' already exists")
        
        department = Department(**department_data)
        db.add(department)
        await db.commit()
        await db.refresh(department)
        logger.info(f"Created department: {department.name}")
        return department

    @staticmethod
    async def update(
        db: AsyncSession,
        department_id: int,
        department_data: Dict[str, Any],
    ) -> Optional[Department]:
        """Update department information."""
        department = await DepartmentService.get_by_id(db, department_id)
        if not department:
            return None

        for key, value in department_data.items():
            if hasattr(department, key) and value is not None:
                setattr(department, key, value)

        await db.commit()
        await db.refresh(department)
        logger.info(f"Updated department: {department.name}")
        return department

    @staticmethod
    async def delete(db: AsyncSession, department_id: int) -> bool:
        """Delete department."""
        department = await DepartmentService.get_by_id(db, department_id)
        if not department:
            return False

        await db.delete(department)
        await db.commit()
        logger.info(f"Deleted department: {department.name}")
        return True


# Global instance
department_service = DepartmentService()
