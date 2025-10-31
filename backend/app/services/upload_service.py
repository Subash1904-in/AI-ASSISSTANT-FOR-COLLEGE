"""
Upload service - handles file uploads to S3/Firebase Storage.
"""

from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta
import logging
import uuid
import mimetypes

from app.core.config import settings

logger = logging.getLogger(__name__)


class UploadService:
    """Service for file upload and storage management."""

    def __init__(self):
        self.use_s3 = settings.USE_AWS_S3
        self.bucket_name = settings.AWS_S3_BUCKET
        
        if self.use_s3:
            try:
                import boto3
                self.s3_client = boto3.client(
                    's3',
                    aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                    aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
                    region_name=settings.AWS_REGION,
                )
                logger.info("S3 client initialized")
            except ImportError:
                logger.warning("boto3 not installed, S3 upload disabled")
                self.s3_client = None
        else:
            logger.info("Using local file storage")
            self.s3_client = None

    def validate_file(
        self,
        filename: str,
        content_type: str,
        file_size: int,
        allowed_types: Optional[List[str]] = None,
    ) -> bool:
        """Validate file type and size."""
        # Default allowed types
        if allowed_types is None:
            allowed_types = [
                'image/jpeg', 'image/png', 'image/gif', 'image/webp',
                'application/pdf',
                'video/mp4', 'video/webm',
            ]
        
        # Check content type
        if content_type not in allowed_types:
            raise ValueError(f"File type {content_type} not allowed")
        
        # Check file size (max 50MB)
        max_size = 50 * 1024 * 1024  # 50MB
        if file_size > max_size:
            raise ValueError(f"File size exceeds maximum of 50MB")
        
        return True

    def generate_filename(self, original_filename: str) -> str:
        """Generate unique filename preserving extension."""
        ext = original_filename.split('.')[-1] if '.' in original_filename else ''
        unique_id = uuid.uuid4().hex
        timestamp = datetime.utcnow().strftime('%Y%m%d')
        
        if ext:
            return f"{timestamp}_{unique_id}.{ext}"
        return f"{timestamp}_{unique_id}"

    async def upload_file(
        self,
        file_content: bytes,
        filename: str,
        content_type: str,
        folder: str = "uploads",
    ) -> str:
        """
        Upload file to S3 or local storage.
        Returns the public URL of the uploaded file.
        """
        # Generate unique filename
        unique_filename = self.generate_filename(filename)
        key = f"{folder}/{unique_filename}"
        
        if self.use_s3 and self.s3_client:
            # Upload to S3
            try:
                self.s3_client.put_object(
                    Bucket=self.bucket_name,
                    Key=key,
                    Body=file_content,
                    ContentType=content_type,
                )
                
                # Generate public URL
                url = f"https://{self.bucket_name}.s3.{settings.AWS_REGION}.amazonaws.com/{key}"
                logger.info(f"File uploaded to S3: {url}")
                return url
                
            except Exception as e:
                logger.error(f"S3 upload failed: {str(e)}")
                raise RuntimeError(f"Upload failed: {str(e)}")
        else:
            # Local storage fallback
            import os
            
            upload_dir = f"./uploads/{folder}"
            os.makedirs(upload_dir, exist_ok=True)
            
            file_path = os.path.join(upload_dir, unique_filename)
            with open(file_path, 'wb') as f:
                f.write(file_content)
            
            # Return local URL (adjust based on your setup)
            url = f"/static/uploads/{folder}/{unique_filename}"
            logger.info(f"File saved locally: {file_path}")
            return url

    async def delete_file(self, file_url: str) -> bool:
        """Delete file from S3 or local storage."""
        if self.use_s3 and self.s3_client:
            try:
                # Extract key from URL
                key = file_url.split('.amazonaws.com/')[-1]
                
                self.s3_client.delete_object(
                    Bucket=self.bucket_name,
                    Key=key,
                )
                logger.info(f"File deleted from S3: {key}")
                return True
                
            except Exception as e:
                logger.error(f"S3 deletion failed: {str(e)}")
                return False
        else:
            # Local storage
            import os
            
            # Extract local path from URL
            file_path = file_url.replace('/static/', './')
            
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.info(f"File deleted locally: {file_path}")
                return True
            
            return False

    def generate_signed_url(
        self,
        file_key: str,
        expiration: int = 3600,
    ) -> Optional[str]:
        """Generate signed URL for private files (S3 only)."""
        if not self.use_s3 or not self.s3_client:
            return None
        
        try:
            url = self.s3_client.generate_presigned_url(
                'get_object',
                Params={
                    'Bucket': self.bucket_name,
                    'Key': file_key,
                },
                ExpiresIn=expiration,
            )
            return url
        except Exception as e:
            logger.error(f"Failed to generate signed URL: {str(e)}")
            return None


# Global instance
upload_service = UploadService()
