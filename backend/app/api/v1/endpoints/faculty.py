"""Faculty endpoints - complete CRUD operations."""

from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
import logging

from app.core.database import get_db
from app.core.security import require_admin, require_editor, get_current_user
from app.services.faculty_service import faculty_service
from app.schemas.faculty import (
    FacultyCreate,
    FacultyUpdate,
    FacultyResponse,
    FacultyListResponse,
)

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/", response_model=FacultyListResponse)
async def get_faculty_list(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    department_id: Optional[int] = Query(None),
    search: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
):
    """
    Get list of faculty members with optional filtering.
    
    - **skip**: Number of records to skip (for pagination)
    - **limit**: Maximum number of records to return
    - **department_id**: Filter by department
    - **search**: Search by name, email, or employee ID
    """
    faculty_list = await faculty_service.get_all(
        db=db,
        skip=skip,
        limit=limit,
        department_id=department_id,
        search=search,
    )

    return {
        "total": len(faculty_list),
        "items": faculty_list,
        "skip": skip,
        "limit": limit,
    }


@router.get("/{faculty_id}", response_model=FacultyResponse)
async def get_faculty_member(
    faculty_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Get specific faculty member details by ID."""
    faculty = await faculty_service.get_by_id(db, faculty_id)
    
    if not faculty:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Faculty member with ID {faculty_id} not found",
        )
    
    return faculty


@router.post("/", response_model=FacultyResponse, status_code=status.HTTP_201_CREATED)
async def create_faculty(
    faculty_data: FacultyCreate,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(require_editor),
):
    """
    Create a new faculty member.
    
    Requires: Editor or Admin role
    """
    # Check if employee_id already exists
    existing = await faculty_service.get_by_id(db, faculty_data.employee_id)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Faculty with employee ID {faculty_data.employee_id} already exists",
        )
    
    # Check if email already exists (if provided)
    if faculty_data.email:
        existing_email = await faculty_service.get_by_email(db, faculty_data.email)
        if existing_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Faculty with email {faculty_data.email} already exists",
            )
    
    faculty = await faculty_service.create(db, faculty_data.model_dump())
    logger.info(f"Faculty created: {faculty.name} by user {current_user.get('email')}")
    
    return faculty


@router.put("/{faculty_id}", response_model=FacultyResponse)
async def update_faculty(
    faculty_id: int,
    faculty_data: FacultyUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(require_editor),
):
    """
    Update faculty member information.
    
    Requires: Editor or Admin role
    """
    faculty = await faculty_service.update(
        db,
        faculty_id,
        faculty_data.model_dump(exclude_unset=True),
    )
    
    if not faculty:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Faculty member with ID {faculty_id} not found",
        )
    
    logger.info(f"Faculty updated: {faculty.name} by user {current_user.get('email')}")
    return faculty


@router.delete("/{faculty_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_faculty(
    faculty_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(require_admin),
):
    """
    Delete a faculty member.
    
    Requires: Admin role
    """
    success = await faculty_service.delete(db, faculty_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Faculty member with ID {faculty_id} not found",
        )
    
    logger.info(f"Faculty deleted: ID {faculty_id} by user {current_user.get('email')}")


@router.post("/import/csv")
async def import_faculty_csv(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(require_editor),
):
    """
    Bulk import faculty from CSV file.
    
    Expected columns: name, employee_id, designation, department_code, email, phone, office
    
    Requires: Editor or Admin role
    """
    if not file.filename.endswith('.csv'):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File must be a CSV file",
        )
    
    try:
        content = await file.read()
        csv_content = content.decode('utf-8')
        
        result = await faculty_service.bulk_import(db, csv_content)
        
        logger.info(
            f"Faculty bulk import: {result['created']} created, "
            f"{result['updated']} updated by user {current_user.get('email')}"
        )
        
        return {
            "message": "Import completed",
            "created": result["created"],
            "updated": result["updated"],
            "total_processed": result["total_processed"],
            "errors": result["errors"],
        }
    
    except Exception as e:
        logger.error(f"CSV import error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process CSV file: {str(e)}",
        )
