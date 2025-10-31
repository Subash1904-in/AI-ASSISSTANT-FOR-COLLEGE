"""Upload endpoints - file upload and media management."""

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from typing import Optional, List
from datetime import datetime
import logging

from app.core.security import require_editor, require_admin
from app.services.upload_service import upload_service
from app.schemas.upload import UploadResponse

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/", response_model=UploadResponse)
async def upload_file(
    file: UploadFile = File(...),
    folder: str = Form("general"),
    current_user: dict = Depends(require_editor),
):
    """
    Upload a file to cloud storage.
    
    Requires: Editor or Admin role
    
    Supported file types:
    - Images: JPEG, PNG, GIF, WebP
    - Documents: PDF
    - Videos: MP4, WebM
    
    Maximum file size: 50MB
    """
    try:
        # Read file content
        content = await file.read()
        
        # Validate file
        upload_service.validate_file(
            filename=file.filename,
            content_type=file.content_type,
            file_size=len(content),
        )
        
        # Upload file
        url = await upload_service.upload_file(
            file_content=content,
            filename=file.filename,
            content_type=file.content_type,
            folder=folder,
        )
        
        logger.info(
            f"File uploaded: {file.filename} by user {current_user.get('email')}"
        )
        
        return {
            "url": url,
            "filename": file.filename,
            "content_type": file.content_type,
            "size": len(content),
        }
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        logger.error(f"Upload failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Upload failed: {str(e)}",
        )


@router.post("/poster")
async def upload_event_poster(
    file: UploadFile = File(...),
    current_user: dict = Depends(require_editor),
):
    """
    Upload event poster image.
    
    Requires: Editor or Admin role
    Automatically saves to 'posters' folder.
    """
    try:
        content = await file.read()
        
        # Validate image types only
        allowed_types = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
        upload_service.validate_file(
            filename=file.filename,
            content_type=file.content_type,
            file_size=len(content),
            allowed_types=allowed_types,
        )
        
        url = await upload_service.upload_file(
            file_content=content,
            filename=file.filename,
            content_type=file.content_type,
            folder="posters",
        )
        
        logger.info(f"Poster uploaded by user {current_user.get('email')}")
        
        return {
            "url": url,
            "filename": file.filename,
            "content_type": file.content_type,
            "size": len(content),
        }
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        logger.error(f"Poster upload failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Upload failed: {str(e)}",
        )


@router.post("/profile")
async def upload_profile_photo(
    file: UploadFile = File(...),
    current_user: dict = Depends(require_editor),
):
    """
    Upload faculty profile photo.
    
    Requires: Editor or Admin role
    """
    try:
        content = await file.read()
        
        # Validate image types only
        allowed_types = ['image/jpeg', 'image/png', 'image/webp']
        upload_service.validate_file(
            filename=file.filename,
            content_type=file.content_type,
            file_size=len(content),
            allowed_types=allowed_types,
        )
        
        url = await upload_service.upload_file(
            file_content=content,
            filename=file.filename,
            content_type=file.content_type,
            folder="profiles",
        )
        
        logger.info(f"Profile photo uploaded by user {current_user.get('email')}")
        
        return {
            "url": url,
            "filename": file.filename,
            "content_type": file.content_type,
            "size": len(content),
        }
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        logger.error(f"Profile upload failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Upload failed: {str(e)}",
        )


@router.delete("/")
async def delete_file(
    file_url: str,
    current_user: dict = Depends(require_admin),
):
    """
    Delete a file from storage.
    
    Requires: Admin role
    """
    success = await upload_service.delete_file(file_url)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found or deletion failed",
        )
    
    logger.info(f"File deleted: {file_url} by user {current_user.get('email')}")
    
    return {"message": "File deleted successfully"}


@router.post("/signed-url")
async def generate_signed_url(
    file_key: str,
    expiration: int = 3600,
    current_user: dict = Depends(require_editor),
):
    """
    Generate a signed URL for private file access.
    
    Requires: Editor or Admin role
    Only works with S3 storage.
    """
    url = upload_service.generate_signed_url(file_key, expiration)
    
    if not url:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Signed URLs not available (S3 not configured)",
        )
    
    return {
        "signed_url": url,
        "expires_in": expiration,
    }
