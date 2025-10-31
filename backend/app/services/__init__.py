"""Services module - business logic layer."""

from app.services.ai_service import ai_service, AIService
from app.services.faculty_service import faculty_service, FacultyService
from app.services.event_service import event_service, EventService
from app.services.timetable_service import timetable_service, TimetableService
from app.services.department_service import department_service, DepartmentService
from app.services.upload_service import upload_service, UploadService

__all__ = [
    "ai_service",
    "AIService",
    "faculty_service",
    "FacultyService",
    "event_service",
    "EventService",
    "timetable_service",
    "TimetableService",
    "department_service",
    "DepartmentService",
    "upload_service",
    "UploadService",
]
