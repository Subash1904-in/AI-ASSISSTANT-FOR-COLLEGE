"""
AI and RAG (Retrieval Augmented Generation) services.
"""

from typing import List, Dict, Any, Optional, Tuple
import logging
from openai import AsyncOpenAI
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
import hashlib
import json

from app.core.config import settings
from app.core.redis_client import cache_service

logger = logging.getLogger(__name__)


class VectorDBService:
    """Service for vector database operations using ChromaDB."""

    def __init__(self):
        self.client: Optional[chromadb.Client] = None
        self.collection = None
        self.collection_name = "college_knowledge_base"

    def initialize(self):
        """Initialize ChromaDB client and collection."""
        try:
            if settings.CHROMA_HOST and settings.CHROMA_PORT:
                # Connect to remote ChromaDB
                self.client = chromadb.HttpClient(
                    host=settings.CHROMA_HOST,
                    port=settings.CHROMA_PORT,
                )
            else:
                # Use local persistent storage
                self.client = chromadb.PersistentClient(
                    path=settings.CHROMA_PERSIST_DIR,
                    settings=Settings(anonymized_telemetry=False),
                )

            # Get or create collection
            self.collection = self.client.get_or_create_collection(
                name=self.collection_name,
                metadata={"description": "College information knowledge base"},
            )

            logger.info(f"ChromaDB initialized with collection: {self.collection_name}")

        except Exception as e:
            logger.error(f"Failed to initialize ChromaDB: {e}")
            raise

    def add_documents(
        self,
        documents: List[str],
        metadatas: List[Dict[str, Any]],
        ids: Optional[List[str]] = None,
    ) -> bool:
        """Add documents to vector database."""
        if not self.collection:
            self.initialize()

        try:
            # Generate IDs if not provided
            if not ids:
                ids = [hashlib.md5(doc.encode()).hexdigest() for doc in documents]

            self.collection.add(
                documents=documents,
                metadatas=metadatas,
                ids=ids,
            )

            logger.info(f"Added {len(documents)} documents to vector DB")
            return True

        except Exception as e:
            logger.error(f"Failed to add documents: {e}")
            return False

    def search(
        self,
        query: str,
        n_results: int = 5,
        filter_metadata: Optional[Dict[str, Any]] = None,
    ) -> List[Dict[str, Any]]:
        """Search for relevant documents."""
        if not self.collection:
            self.initialize()

        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=n_results,
                where=filter_metadata,
            )

            # Format results
            formatted_results = []
            if results["documents"] and len(results["documents"]) > 0:
                for i, doc in enumerate(results["documents"][0]):
                    formatted_results.append({
                        "content": doc,
                        "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                        "distance": results["distances"][0][i] if results["distances"] else 0,
                    })

            logger.info(f"Vector search returned {len(formatted_results)} results")
            return formatted_results

        except Exception as e:
            logger.error(f"Vector search failed: {e}")
            return []

    def delete_by_metadata(self, metadata_filter: Dict[str, Any]) -> bool:
        """Delete documents by metadata filter."""
        if not self.collection:
            self.initialize()

        try:
            self.collection.delete(where=metadata_filter)
            logger.info(f"Deleted documents with filter: {metadata_filter}")
            return True
        except Exception as e:
            logger.error(f"Failed to delete documents: {e}")
            return False


class EmbeddingService:
    """Service for generating embeddings using sentence transformers."""

    def __init__(self):
        self.model = None
        self.model_name = "all-MiniLM-L6-v2"  # Fast and efficient

    def initialize(self):
        """Load the embedding model."""
        try:
            self.model = SentenceTransformer(self.model_name)
            logger.info(f"Embedding model loaded: {self.model_name}")
        except Exception as e:
            logger.error(f"Failed to load embedding model: {e}")
            raise

    def embed(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for texts."""
        if not self.model:
            self.initialize()

        try:
            embeddings = self.model.encode(texts, show_progress_bar=False)
            return embeddings.tolist()
        except Exception as e:
            logger.error(f"Embedding generation failed: {e}")
            return []


class OpenAIService:
    """Service for OpenAI API calls."""

    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

    async def generate_response(
        self,
        prompt: str,
        system_message: Optional[str] = None,
        temperature: float = None,
        max_tokens: int = None,
    ) -> Tuple[Optional[str], Optional[Dict]]:
        """
        Generate response using OpenAI API.
        Returns (response_text, metadata)
        """
        try:
            temperature = temperature or settings.OPENAI_TEMPERATURE
            max_tokens = max_tokens or settings.OPENAI_MAX_TOKENS

            messages = []
            if system_message:
                messages.append({"role": "system", "content": system_message})
            messages.append({"role": "user", "content": prompt})

            response = await self.client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )

            answer = response.choices[0].message.content
            metadata = {
                "model": response.model,
                "usage": {
                    "prompt_tokens": response.usage.prompt_tokens,
                    "completion_tokens": response.usage.completion_tokens,
                    "total_tokens": response.usage.total_tokens,
                },
                "finish_reason": response.choices[0].finish_reason,
            }

            logger.info(f"OpenAI response generated. Tokens: {metadata['usage']['total_tokens']}")
            return answer, metadata

        except Exception as e:
            logger.error(f"OpenAI API call failed: {e}")
            return None, {"error": str(e)}

    async def generate_embedding(self, text: str) -> Optional[List[float]]:
        """Generate embedding using OpenAI API."""
        try:
            response = await self.client.embeddings.create(
                model=settings.OPENAI_EMBEDDING_MODEL,
                input=text,
            )
            return response.data[0].embedding
        except Exception as e:
            logger.error(f"OpenAI embedding generation failed: {e}")
            return None


class RAGPipeline:
    """Complete RAG (Retrieval Augmented Generation) pipeline."""

    def __init__(self):
        self.vector_db = VectorDBService()
        self.openai_service = OpenAIService()

    async def initialize(self):
        """Initialize all services."""
        self.vector_db.initialize()

    async def query(
        self,
        user_query: str,
        locale: str = "en_IN",
        use_cache: bool = True,
    ) -> Dict[str, Any]:
        """
        Process a user query through the complete RAG pipeline.

        Steps:
        1. Check cache
        2. Retrieve relevant documents from vector DB
        3. Construct prompt with context
        4. Call OpenAI API
        5. Post-process and format response
        6. Cache result
        """
        # Generate cache key
        cache_key = f"rag_query:{hashlib.sha256((user_query + locale).encode()).hexdigest()[:16]}"

        # Check cache
        if use_cache and settings.QUERY_CACHE_ENABLED:
            cached = await cache_service.get(cache_key)
            if cached:
                logger.info(f"Cache hit for query: {user_query[:50]}")
                result = json.loads(cached)
                result["cached"] = True
                return result

        try:
            # Step 1: Retrieve relevant documents
            retrieved_docs = self.vector_db.search(
                query=user_query,
                n_results=5,
            )

            # Step 2: Construct context from retrieved documents
            context = self._build_context(retrieved_docs)

            # Step 3: Build prompt
            system_message = self._get_system_prompt(locale)
            prompt = self._build_prompt(user_query, context)

            # Step 4: Call OpenAI API
            answer, metadata = await self.openai_service.generate_response(
                prompt=prompt,
                system_message=system_message,
            )

            if not answer:
                # Fallback to cached response or default message
                answer = self._get_fallback_response(user_query)
                metadata = {"fallback": True}

            # Step 5: Post-process response
            result = {
                "answer": answer,
                "confidence": self._calculate_confidence(retrieved_docs),
                "sources": self._format_sources(retrieved_docs),
                "suggestions": self._generate_suggestions(user_query),
                "navigation_link": self._check_navigation_intent(user_query),
                "cached": False,
                "metadata": metadata,
            }

            # Step 6: Cache the result
            if use_cache and settings.QUERY_CACHE_ENABLED:
                await cache_service.set(
                    cache_key,
                    json.dumps(result),
                    ttl=settings.CACHE_TTL_SECONDS,
                )

            logger.info(f"RAG query processed: {user_query[:50]}")
            return result

        except Exception as e:
            logger.error(f"RAG pipeline error: {e}")
            return {
                "answer": "I apologize, but I'm having trouble processing your question right now. Please try again or rephrase your query.",
                "confidence": 0.0,
                "sources": [],
                "suggestions": [],
                "navigation_link": None,
                "cached": False,
                "error": str(e),
            }

    def _build_context(self, retrieved_docs: List[Dict[str, Any]]) -> str:
        """Build context string from retrieved documents."""
        if not retrieved_docs:
            return "No relevant information found in the knowledge base."

        context_parts = []
        for i, doc in enumerate(retrieved_docs[:3], 1):  # Use top 3 results
            context_parts.append(f"[Source {i}]: {doc['content']}")

        return "\n\n".join(context_parts)

    def _get_system_prompt(self, locale: str) -> str:
        """Get system prompt for the AI."""
        return """You are a helpful virtual receptionist for a college campus.
Your role is to provide accurate, concise, and friendly answers to questions about:
- Faculty members and their contact information
- Department locations and information
- Class schedules and timetables
- Campus events and activities
- Building locations and navigation
- College facilities and services

Guidelines:
- Be concise and direct
- Provide specific details when available (names, room numbers, times)
- If you don't know something, say so politely
- Suggest where the person can get more information
- Be friendly and professional
- Do not make up information - only use what's in the provided context
- For contact details, always reference the official sources

Answer in a conversational but professional tone."""

    def _build_prompt(self, query: str, context: str) -> str:
        """Build the complete prompt with context."""
        return f"""Based on the following information from our college knowledge base:

{context}

Question: {query}

Please provide a helpful and accurate answer based on the information above. If the information isn't in the context, politely say you don't have that specific information and suggest alternatives."""

    def _calculate_confidence(self, retrieved_docs: List[Dict[str, Any]]) -> float:
        """Calculate confidence score based on retrieval results."""
        if not retrieved_docs:
            return 0.0

        # Use distance/similarity from top result
        top_distance = retrieved_docs[0].get("distance", 1.0)
        
        # Convert distance to confidence (lower distance = higher confidence)
        # Assuming cosine distance where 0 = identical, 2 = opposite
        confidence = max(0.0, min(1.0, 1.0 - (top_distance / 2.0)))
        
        return round(confidence, 2)

    def _format_sources(self, retrieved_docs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Format source documents for response."""
        sources = []
        for doc in retrieved_docs[:3]:
            metadata = doc.get("metadata", {})
            sources.append({
                "type": metadata.get("type", "document"),
                "title": metadata.get("title", "College Information"),
                "url": metadata.get("url", "#"),
            })
        return sources

    def _generate_suggestions(self, query: str) -> List[str]:
        """Generate follow-up question suggestions."""
        # TODO: Make this smarter based on query intent
        default_suggestions = [
            "Where is the library?",
            "What are today's events?",
            "Show me the AI & DS department",
            "Faculty contact details",
        ]
        return default_suggestions

    def _check_navigation_intent(self, query: str) -> Optional[str]:
        """Check if query requires navigation and return navigation link."""
        navigation_keywords = ["where", "location", "find", "navigate", "directions", "how to reach"]
        
        query_lower = query.lower()
        if any(keyword in query_lower for keyword in navigation_keywords):
            # TODO: Extract location and build proper navigation link
            return f"/api/v1/navigate/?query={query}"
        
        return None

    def _get_fallback_response(self, query: str) -> str:
        """Get fallback response when AI fails."""
        return f"""I apologize, but I'm having trouble accessing my knowledge base right now. 
        
However, I can suggest:
1. Visit the college reception desk for immediate assistance
2. Check the college website for general information
3. Call the main office at [phone number]
4. Email your query to info@college.edu

Please try asking your question again in a moment."""


# Global instances
vector_db_service = VectorDBService()
openai_service = OpenAIService()
rag_pipeline = RAGPipeline()
