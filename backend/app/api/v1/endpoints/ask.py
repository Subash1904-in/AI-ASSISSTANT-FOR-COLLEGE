"""
AI Query endpoint - main endpoint for asking questions.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from typing import Optional, List
import hashlib
import json
import logging

from app.core.security import get_current_user
from app.core.redis_client import cache_service
from app.services.ai_service import rag_pipeline

router = APIRouter()
logger = logging.getLogger(__name__)


class QueryRequest(BaseModel):
    """Schema for query request."""
    query: str = Field(..., min_length=1, max_length=1000)
    locale: str = Field(default="en_IN")
    kiosk_id: Optional[str] = None
    context: Optional[dict] = None


class QueryResponse(BaseModel):
    """Schema for query response."""
    answer: str
    confidence: Optional[float] = None
    sources: Optional[List[dict]] = None
    suggestions: Optional[List[str]] = None
    navigation_link: Optional[str] = None
    cached: bool = False


@router.post("/", response_model=QueryResponse)
async def ask_question(
    request: QueryRequest,
):
    """
    Process a user query and return an AI-generated answer.
    
    Flow:
    1. Check cache for existing answer
    2. If not cached, run through AI pipeline:
       - Check structured DB for direct answers
       - Run semantic search (RAG)
       - Call OpenAI API or local LLM
    3. Cache the result
    4. Return answer with sources and suggestions
    """
    
    try:
        # Process query through RAG pipeline
        result = await rag_pipeline.query(
            user_query=request.query,
            locale=request.locale,
            use_cache=True,
        )
        
        logger.info(
            f"Query processed: {request.query[:50]} | "
            f"Confidence: {result.get('confidence', 0)} | "
            f"Cached: {result.get('cached', False)}"
        )
        
        return result
        
    except Exception as e:
        logger.error(f"Query processing error: {e}", exc_info=True)
        
        # Return user-friendly error response
        return {
            "answer": "I apologize, but I'm having trouble processing your question right now. Please try again in a moment or visit the reception desk for immediate assistance.",
            "confidence": 0.0,
            "sources": [],
            "suggestions": [
                "Where is the library?",
                "What are today's events?",
                "Show me the AI & DS department",
                "Faculty contact details",
            ],
            "navigation_link": None,
            "cached": False,
        }


@router.get("/suggestions")
async def get_query_suggestions():
    """Get suggested quick questions for users."""
    return {
        "suggestions": [
            "Where is the library?",
            "What are today's events?",
            "Show me the AI & DS department",
            "When is the next seminar?",
            "How do I reach the principal's office?",
            "What classes are happening now?",
            "Faculty contact details",
            "Campus map",
        ]
    }
