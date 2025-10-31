"""
API router for version 1.
"""

from fastapi import APIRouter

from app.api.v1.endpoints import (
    auth,
    ask,
    upload,
    kiosk,
    navigate,
    timetable,
    events,
    faculty,
    departments,
)

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(ask.router, prefix="/ask", tags=["AI Query"])
api_router.include_router(upload.router, prefix="/upload", tags=["Upload"])
api_router.include_router(kiosk.router, prefix="/kiosk", tags=["Kiosk"])
api_router.include_router(navigate.router, prefix="/navigate", tags=["Navigation"])
api_router.include_router(timetable.router, prefix="/timetable", tags=["Timetable"])
api_router.include_router(events.router, prefix="/events", tags=["Events"])
api_router.include_router(faculty.router, prefix="/faculty", tags=["Faculty"])
api_router.include_router(departments.router, prefix="/departments", tags=["Departments"])
