"""Timetable endpoints - complete CRUD and import operations."""

from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
import csv
import io
import logging
from datetime import time

from app.core.database import get_db
from app.core.security import require_admin, require_editor
from app.services.timetable_service import timetable_service
from app.schemas.timetable import (
    TimetableCreate,
    TimetableUpdate,
    TimetableResponse,
    TimetableListResponse,
    TimetableBulkCreate,
)

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/", response_model=TimetableListResponse)
async def get_timetable(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    department_id: Optional[int] = Query(None),
    day: Optional[str] = Query(None),
    room: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
):
    """
    Get timetable entries with optional filtering.
    
    - **department_id**: Filter by department
    - **day**: Filter by day of week (Monday, Tuesday, etc.)
    - **room**: Filter by room number
    """
    entries = await timetable_service.get_all(
        db=db,
        skip=skip,
        limit=limit,
        department_id=department_id,
        day=day,
        room=room,
    )

    return {
        "total": len(entries),
        "items": entries,
        "skip": skip,
        "limit": limit,
    }


@router.get("/faculty/{faculty_id}", response_model=list[TimetableResponse])
async def get_faculty_timetable(
    faculty_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Get timetable for a specific faculty member."""
    entries = await timetable_service.get_by_faculty(db, faculty_id)
    return entries


@router.get("/department/{department_id}/day/{day}", response_model=list[TimetableResponse])
async def get_department_day_timetable(
    department_id: int,
    day: str,
    db: AsyncSession = Depends(get_db),
):
    """Get timetable for a specific department on a specific day."""
    if day not in ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid day: {day}",
        )
    
    entries = await timetable_service.get_by_department_and_day(db, department_id, day)
    return entries


@router.get("/{timetable_id}", response_model=TimetableResponse)
async def get_timetable_entry(
    timetable_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Get specific timetable entry."""
    entry = await timetable_service.get_by_id(db, timetable_id)
    
    if not entry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Timetable entry with ID {timetable_id} not found",
        )
    
    return entry


@router.post("/", response_model=TimetableResponse, status_code=status.HTTP_201_CREATED)
async def create_timetable_entry(
    timetable_data: TimetableCreate,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(require_editor),
):
    """
    Create a new timetable entry.
    
    Requires: Editor or Admin role
    """
    entry = await timetable_service.create(db, timetable_data.model_dump())
    logger.info(f"Timetable entry created by user {current_user.get('email')}")
    
    return entry


@router.post("/bulk", response_model=list[TimetableResponse])
async def bulk_create_timetable(
    bulk_data: TimetableBulkCreate,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(require_editor),
):
    """
    Create multiple timetable entries in bulk.
    
    Requires: Editor or Admin role
    If replace_existing=True, deletes all entries for the department first.
    """
    if bulk_data.replace_existing and bulk_data.entries:
        # Get department_id from first entry (assuming all entries are for same dept)
        dept_id = bulk_data.entries[0].department_id
        deleted_count = await timetable_service.delete_by_department(db, dept_id)
        logger.info(f"Deleted {deleted_count} existing entries for department {dept_id}")
    
    entries_data = [entry.model_dump() for entry in bulk_data.entries]
    entries = await timetable_service.create_bulk(db, entries_data)
    
    logger.info(f"Bulk created {len(entries)} timetable entries by user {current_user.get('email')}")
    return entries


@router.post("/import-csv")
async def import_timetable_csv(
    file: UploadFile = File(...),
    department_id: int = Query(...),
    replace_existing: bool = Query(False),
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(require_editor),
):
    """
    Import timetable from CSV file.
    
    Requires: Editor or Admin role
    
    CSV Format:
    day_of_week,start_time,end_time,subject,subject_code,faculty_id,room,session_type,semester,section,batch
    Monday,09:00,10:00,Data Structures,CS201,5,A101,Lecture,3,A,Batch1
    
    - Times should be in HH:MM format
    - day_of_week: Monday, Tuesday, etc.
    """
    if not file.filename.endswith('.csv'):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File must be a CSV file",
        )
    
    try:
        # Read CSV file
        contents = await file.read()
        csv_data = io.StringIO(contents.decode('utf-8'))
        csv_reader = csv.DictReader(csv_data)
        
        entries_data = []
        for row in csv_reader:
            # Parse times
            start_time = time.fromisoformat(row['start_time'])
            end_time = time.fromisoformat(row['end_time'])
            
            entry_data = {
                'department_id': department_id,
                'day_of_week': row['day_of_week'],
                'start_time': start_time,
                'end_time': end_time,
                'subject': row['subject'],
                'subject_code': row.get('subject_code'),
                'faculty_id': int(row['faculty_id']) if row.get('faculty_id') else None,
                'room': row.get('room'),
                'session_type': row.get('session_type'),
                'semester': int(row['semester']) if row.get('semester') else None,
                'section': row.get('section'),
                'batch': row.get('batch'),
            }
            entries_data.append(entry_data)
        
        # Delete existing if requested
        if replace_existing:
            deleted_count = await timetable_service.delete_by_department(db, department_id)
            logger.info(f"Deleted {deleted_count} existing entries for department {department_id}")
        
        # Bulk create
        entries = await timetable_service.create_bulk(db, entries_data)
        
        logger.info(
            f"CSV import: {len(entries)} entries for dept {department_id} by {current_user.get('email')}"
        )
        
        return {
            "message": f"Successfully imported {len(entries)} timetable entries",
            "count": len(entries),
        }
        
    except Exception as e:
        logger.error(f"CSV import failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"CSV import failed: {str(e)}",
        )


@router.put("/{timetable_id}", response_model=TimetableResponse)
async def update_timetable_entry(
    timetable_id: int,
    timetable_data: TimetableUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(require_editor),
):
    """
    Update timetable entry.
    
    Requires: Editor or Admin role
    """
    entry = await timetable_service.update(
        db,
        timetable_id,
        timetable_data.model_dump(exclude_unset=True),
    )
    
    if not entry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Timetable entry with ID {timetable_id} not found",
        )
    
    logger.info(f"Timetable entry updated: ID {timetable_id} by user {current_user.get('email')}")
    return entry


@router.delete("/{timetable_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_timetable_entry(
    timetable_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(require_admin),
):
    """
    Delete timetable entry.
    
    Requires: Admin role
    """
    success = await timetable_service.delete(db, timetable_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Timetable entry with ID {timetable_id} not found",
        )
    
    logger.info(f"Timetable entry deleted: ID {timetable_id} by user {current_user.get('email')}")
