"""Departments endpoints - complete CRUD operations."""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
import logging

from app.core.database import get_db
from app.core.security import require_admin, require_editor
from app.services.department_service import department_service
from app.schemas.department import (
    DepartmentCreate,
    DepartmentUpdate,
    DepartmentResponse,
    DepartmentListResponse,
)

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/", response_model=DepartmentListResponse)
async def get_departments(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: AsyncSession = Depends(get_db),
):
    """
    Get list of all departments.
    """
    departments = await department_service.get_all(
        db=db,
        skip=skip,
        limit=limit,
    )

    return {
        "total": len(departments),
        "items": departments,
    }


@router.get("/{department_id}", response_model=DepartmentResponse)
async def get_department(
    department_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Get specific department details."""
    department = await department_service.get_by_id(db, department_id)
    
    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Department with ID {department_id} not found",
        )
    
    return department


@router.post("/", response_model=DepartmentResponse, status_code=status.HTTP_201_CREATED)
async def create_department(
    department_data: DepartmentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(require_admin),
):
    """
    Create a new department.
    
    Requires: Admin role
    """
    try:
        department = await department_service.create(db, department_data.model_dump())
        logger.info(f"Department created: {department.name} by user {current_user.get('email')}")
        return department
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.put("/{department_id}", response_model=DepartmentResponse)
async def update_department(
    department_id: int,
    department_data: DepartmentUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(require_admin),
):
    """
    Update department information.
    
    Requires: Admin role
    """
    department = await department_service.update(
        db,
        department_id,
        department_data.model_dump(exclude_unset=True),
    )
    
    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Department with ID {department_id} not found",
        )
    
    logger.info(f"Department updated: {department.name} by user {current_user.get('email')}")
    return department


@router.delete("/{department_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_department(
    department_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(require_admin),
):
    """
    Delete a department.
    
    Requires: Admin role
    Note: This will fail if there are related faculty or timetable entries.
    """
    success = await department_service.delete(db, department_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Department with ID {department_id} not found",
        )
    
    logger.info(f"Department deleted: ID {department_id} by user {current_user.get('email')}")
