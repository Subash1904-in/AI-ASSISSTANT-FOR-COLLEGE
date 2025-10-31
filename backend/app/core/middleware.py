"""
Custom middleware for the application.
"""

from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
import time
import logging
from typing import Callable
import hashlib

from app.core.config import settings
from app.core.redis_client import get_redis_client

logger = logging.getLogger(__name__)


class LoggingMiddleware(BaseHTTPMiddleware):
    """Middleware to log all requests and responses."""

    async def dispatch(self, request: Request, call_next: Callable):
        start_time = time.time()
        
        # Log request
        logger.info(
            f"Request: {request.method} {request.url.path}",
            extra={
                "method": request.method,
                "path": request.url.path,
                "client": request.client.host if request.client else None,
            },
        )

        # Process request
        response = await call_next(request)

        # Calculate duration
        duration = time.time() - start_time

        # Log response
        logger.info(
            f"Response: {response.status_code} - {duration:.3f}s",
            extra={
                "status_code": response.status_code,
                "duration": duration,
                "path": request.url.path,
            },
        )

        # Add custom header with response time
        response.headers["X-Process-Time"] = str(duration)

        return response


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Middleware for rate limiting requests."""

    async def dispatch(self, request: Request, call_next: Callable):
        # Skip rate limiting for health checks
        if request.url.path in ["/health", "/", "/metrics"]:
            return await call_next(request)

        # Get client identifier (IP address or API key)
        client_id = request.client.host if request.client else "unknown"
        
        # Check for API key in headers
        api_key = request.headers.get("X-API-Key")
        if api_key:
            client_id = hashlib.sha256(api_key.encode()).hexdigest()[:16]

        # Rate limit key
        minute_key = f"rate_limit:{client_id}:minute"
        hour_key = f"rate_limit:{client_id}:hour"

        try:
            redis_client = await get_redis_client()

            # Check minute limit
            minute_count = await redis_client.incr(minute_key)
            if minute_count == 1:
                await redis_client.expire(minute_key, 60)

            if minute_count > settings.RATE_LIMIT_PER_MINUTE:
                return JSONResponse(
                    status_code=429,
                    content={
                        "detail": "Rate limit exceeded. Please try again later.",
                        "retry_after": 60,
                    },
                )

            # Check hour limit
            hour_count = await redis_client.incr(hour_key)
            if hour_count == 1:
                await redis_client.expire(hour_key, 3600)

            if hour_count > settings.RATE_LIMIT_PER_HOUR:
                return JSONResponse(
                    status_code=429,
                    content={
                        "detail": "Hourly rate limit exceeded.",
                        "retry_after": 3600,
                    },
                )

        except Exception as e:
            logger.error(f"Rate limiting error: {e}")
            # Continue without rate limiting if Redis is unavailable

        return await call_next(request)
