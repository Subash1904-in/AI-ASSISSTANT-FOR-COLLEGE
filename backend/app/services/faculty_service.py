"""
Faculty service - business logic for faculty operations.
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_, and_
from sqlalchemy.orm import joinedload
import logging
import csv
import io

from app.models.faculty import Faculty
from app.models.department import Department

logger = logging.getLogger(__name__)


class FacultyService:
    """Service for faculty-related operations."""

    @staticmethod
    async def get_all(
        db: AsyncSession,
        skip: int = 0,
        limit: int = 100,
        department_id: Optional[int] = None,
        search: Optional[str] = None,
    ) -> List[Faculty]:
        """Get all faculty members with optional filtering."""
        query = select(Faculty).options(joinedload(Faculty.department))

        # Filter by department
        if department_id:
            query = query.filter(Faculty.department_id == department_id)

        # Search by name or email
        if search:
            search_pattern = f"%{search}%"
            query = query.filter(
                or_(
                    Faculty.name.ilike(search_pattern),
                    Faculty.email.ilike(search_pattern),
                    Faculty.employee_id.ilike(search_pattern),
                )
            )

        query = query.offset(skip).limit(limit)
        result = await db.execute(query)
        return result.scalars().all()

    @staticmethod
    async def get_by_id(db: AsyncSession, faculty_id: int) -> Optional[Faculty]:
        """Get faculty by ID."""
        query = select(Faculty).options(joinedload(Faculty.department)).filter(Faculty.id == faculty_id)
        result = await db.execute(query)
        return result.scalar_one_or_none()

    @staticmethod
    async def get_by_email(db: AsyncSession, email: str) -> Optional[Faculty]:
        """Get faculty by email."""
        query = select(Faculty).filter(Faculty.email == email)
        result = await db.execute(query)
        return result.scalar_one_or_none()

    @staticmethod
    async def create(db: AsyncSession, faculty_data: Dict[str, Any]) -> Faculty:
        """Create a new faculty member."""
        faculty = Faculty(**faculty_data)
        db.add(faculty)
        await db.commit()
        await db.refresh(faculty)
        logger.info(f"Created faculty: {faculty.name} (ID: {faculty.id})")
        return faculty

    @staticmethod
    async def update(
        db: AsyncSession,
        faculty_id: int,
        faculty_data: Dict[str, Any],
    ) -> Optional[Faculty]:
        """Update faculty information."""
        faculty = await FacultyService.get_by_id(db, faculty_id)
        if not faculty:
            return None

        for key, value in faculty_data.items():
            if hasattr(faculty, key) and value is not None:
                setattr(faculty, key, value)

        await db.commit()
        await db.refresh(faculty)
        logger.info(f"Updated faculty: {faculty.name} (ID: {faculty.id})")
        return faculty

    @staticmethod
    async def delete(db: AsyncSession, faculty_id: int) -> bool:
        """Delete faculty member."""
        faculty = await FacultyService.get_by_id(db, faculty_id)
        if not faculty:
            return False

        await db.delete(faculty)
        await db.commit()
        logger.info(f"Deleted faculty: {faculty.name} (ID: {faculty.id})")
        return True

    @staticmethod
    async def bulk_import(
        db: AsyncSession,
        csv_content: str,
    ) -> Dict[str, Any]:
        """
        Import faculty from CSV file.
        Expected columns: name, employee_id, designation, department_code, email, phone, office
        """
        created = 0
        updated = 0
        errors = []

        try:
            csv_file = io.StringIO(csv_content)
            reader = csv.DictReader(csv_file)

            for row_num, row in enumerate(reader, start=2):
                try:
                    # Get department by code
                    dept_code = row.get("department_code", "").strip()
                    if not dept_code:
                        errors.append(f"Row {row_num}: Missing department_code")
                        continue

                    dept_query = select(Department).filter(Department.code == dept_code)
                    dept_result = await db.execute(dept_query)
                    department = dept_result.scalar_one_or_none()

                    if not department:
                        errors.append(f"Row {row_num}: Department '{dept_code}' not found")
                        continue

                    # Check if faculty exists by employee_id
                    employee_id = row.get("employee_id", "").strip()
                    if not employee_id:
                        errors.append(f"Row {row_num}: Missing employee_id")
                        continue

                    existing_query = select(Faculty).filter(Faculty.employee_id == employee_id)
                    existing_result = await db.execute(existing_query)
                    existing_faculty = existing_result.scalar_one_or_none()

                    faculty_data = {
                        "name": row.get("name", "").strip(),
                        "employee_id": employee_id,
                        "designation": row.get("designation", "").strip() or None,
                        "department_id": department.id,
                        "email": row.get("email", "").strip() or None,
                        "phone": row.get("phone", "").strip() or None,
                        "office": row.get("office", "").strip() or None,
                    }

                    if existing_faculty:
                        # Update existing
                        for key, value in faculty_data.items():
                            if value is not None:
                                setattr(existing_faculty, key, value)
                        updated += 1
                    else:
                        # Create new
                        faculty = Faculty(**faculty_data)
                        db.add(faculty)
                        created += 1

                except Exception as e:
                    errors.append(f"Row {row_num}: {str(e)}")
                    continue

            await db.commit()

            return {
                "created": created,
                "updated": updated,
                "errors": errors,
                "total_processed": created + updated,
            }

        except Exception as e:
            logger.error(f"Bulk import error: {e}")
            await db.rollback()
            raise


# Global instance
faculty_service = FacultyService()
