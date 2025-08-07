"""
Medora AI - Lightweight Backend with PS4, PS5, PS6 Support
Real-time AI conversation with WebSocket support
"""

import asyncio
import json
import time
from typing import Dict, List, Any, Optional
from datetime import datetime
import logging
from dataclasses import dataclass, field
from enum import Enum

from fastapi import FastAPI, HTTPException, Depends, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from pydantic import BaseModel

# Import enhanced RAG routes
from api.enhanced_rag_routes import router as enhanced_rag_router

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Security scheme
security = HTTPBearer()

# Mock user for testing
MOCK_USER = {
    "id": "test_user_123",
    "email": "test@medoli.ai",
    "role": "user",
    "permissions": ["read", "write"]
}

def verify_token(token: str):
    """Verify JWT token"""
    try:
        # For testing, accept any token that starts with "test_token_"
        if token.startswith("test_token_"):
            return {
                "sub": "test@medoli.ai",
                "user_id": "test_user_123",
                "role": "user",
                "exp": datetime.now().timestamp() + 86400,
                "iat": datetime.now().timestamp()
            }
        return None
    except Exception:
        return None

async def get_current_user(credentials = Depends(security)):
    """Get current authenticated user"""
    token = credentials.credentials
    payload = verify_token(token)

    if payload is None:
        raise HTTPException(
            status_code=401,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return MOCK_USER

# Request/Response models
class SearchRequest(BaseModel):
    query: str
    category: str = "all"
    max_results: int = 20

class SearchResult(BaseModel):
    id: str
    title: str
    content: str
    source: str
    category: str
    relevance_score: float
    metadata: Dict[str, Any] = {}

class SearchResponse(BaseModel):
    status: str
    results: List[SearchResult]
    total_count: int
    query: str
    timestamp: str

class KnowledgeSource(BaseModel):
    id: str
    name: str
    description: str
    category: str
    status: str
    last_updated: str

class SourcesResponse(BaseModel):
    status: str
    sources: List[KnowledgeSource]
    total_count: int
    timestamp: str

class DocumentProcessRequest(BaseModel):
    content: str
    document_type: str = "text"
    target_language: Optional[str] = None
    extract_keywords: bool = True
    generate_summary: bool = True
    analyze_sentiment: bool = True

class AudioProcessRequest(BaseModel):
    audio_data: str  # Base64 encoded audio
    audio_format: str = "wav"
    analyze_speakers: bool = True
    transcribe: bool = True
    analyze_sentiment: bool = True

# PS4 RAG Service
class PS4RAGService:
    def __init__(self):
        self.service_name = "PS4 Advanced RAG System"
        self.status = "active"
        self.search_history = []
        self.knowledge_sources = self._initialize_knowledge_sources()
        self.knowledge_base = self._initialize_knowledge_base()

    def _initialize_knowledge_sources(self) -> List[Dict[str, Any]]:
        """Initialize knowledge sources"""
        return [
            {
                "id": "source_1",
                "name": "Technical Documentation",
                "description": "Comprehensive technical documentation and guides",
                "category": "technical_docs",
                "status": "active",
                "last_updated": datetime.now().isoformat()
            },
            {
                "id": "source_2", 
                "name": "Research Papers Database",
                "description": "Academic and research papers across various domains",
                "category": "research_papers",
                "status": "active",
                "last_updated": datetime.now().isoformat()
            },
            {
                "id": "source_3",
                "name": "User Guides & Manuals",
                "description": "User-friendly guides and instruction manuals",
                "category": "user_guides", 
                "status": "active",
                "last_updated": datetime.now().isoformat()
            },
            {
                "id": "source_4",
                "name": "API Documentation",
                "description": "Comprehensive API references and examples",
                "category": "api_docs",
                "status": "active", 
                "last_updated": datetime.now().isoformat()
            },
            {
                "id": "source_5",
                "name": "Tutorials & Examples",
                "description": "Step-by-step tutorials and code examples",
                "category": "tutorials",
                "status": "active",
                "last_updated": datetime.now().isoformat()
            }
        ]

    def _initialize_knowledge_base(self) -> List[Dict[str, Any]]:
        """Initialize sample knowledge base"""
        return [
            {
                "id": "kb_1",
                "title": "Machine Learning Fundamentals",
                "content": "Machine learning is a subset of artificial intelligence that enables systems to learn and improve from experience without being explicitly programmed. Key concepts include supervised learning, unsupervised learning, and reinforcement learning.",
                "source": "Technical Documentation",
                "category": "technical_docs",
                "relevance_score": 0.95,
                "metadata": {"tags": ["AI", "ML", "fundamentals"], "author": "Tech Team"}
            },
            {
                "id": "kb_2", 
                "title": "API Design Best Practices",
                "content": "RESTful API design principles include using proper HTTP methods, status codes, and resource naming conventions. APIs should be stateless, cacheable, and follow a layered system architecture.",
                "source": "API Documentation",
                "category": "api_docs",
                "relevance_score": 0.92,
                "metadata": {"tags": ["API", "REST", "design"], "author": "API Team"}
            },
            {
                "id": "kb_3",
                "title": "Data Science Workflow",
                "content": "The data science workflow typically involves data collection, cleaning, exploration, modeling, evaluation, and deployment. Each step requires careful consideration and validation.",
                "source": "Research Papers Database", 
                "category": "research_papers",
                "relevance_score": 0.88,
                "metadata": {"tags": ["data science", "workflow"], "author": "Research Team"}
            },
            {
                "id": "kb_4",
                "title": "Web Development Tutorial",
                "content": "Modern web development involves frontend frameworks like React, backend technologies like Node.js, and database systems. Understanding HTML, CSS, and JavaScript is fundamental.",
                "source": "Tutorials & Examples",
                "category": "tutorials", 
                "relevance_score": 0.85,
                "metadata": {"tags": ["web", "development", "tutorial"], "author": "Dev Team"}
            },
            {
                "id": "kb_5",
                "title": "Database Optimization",
                "content": "Database optimization techniques include proper indexing, query optimization, normalization, and caching strategies. Performance monitoring and regular maintenance are essential.",
                "source": "Technical Documentation",
                "category": "technical_docs",
                "relevance_score": 0.90,
                "metadata": {"tags": ["database", "optimization"], "author": "DB Team"}
            },
            {
                "id": "kb_6",
                "title": "Project Management Fundamentals",
                "content": "Project management is the practice of initiating, planning, executing, controlling, and closing the work of a team to achieve specific goals and meet specific success criteria. It involves managing scope, time, cost, quality, and resources effectively.",
                "source": "User Guides & Manuals",
                "category": "user_guides",
                "relevance_score": 0.93,
                "metadata": {"tags": ["project management", "leadership", "planning"], "author": "PM Team"}
            },
            {
                "id": "kb_7",
                "title": "Agile Development Methodology",
                "content": "Agile is an iterative approach to project management and software development that helps teams deliver value to their customers faster and with fewer headaches. Instead of betting everything on a big launch, agile teams deliver work in small, consumable increments.",
                "source": "Technical Documentation",
                "category": "technical_docs",
                "relevance_score": 0.91,
                "metadata": {"tags": ["agile", "scrum", "development"], "author": "Agile Team"}
            },
            {
                "id": "kb_8",
                "title": "Cloud Computing Basics",
                "content": "Cloud computing is the on-demand availability of computer system resources, especially data storage and computing power, without direct active management by the user. Major cloud providers include AWS, Azure, and Google Cloud Platform.",
                "source": "Technical Documentation",
                "category": "technical_docs",
                "relevance_score": 0.89,
                "metadata": {"tags": ["cloud", "AWS", "Azure", "GCP"], "author": "Cloud Team"}
            },
            {
                "id": "kb_9",
                "title": "Cybersecurity Best Practices",
                "content": "Cybersecurity involves protecting systems, networks, and programs from digital attacks. Key practices include using strong passwords, enabling two-factor authentication, keeping software updated, and being aware of phishing attempts.",
                "source": "Technical Documentation",
                "category": "technical_docs",
                "relevance_score": 0.87,
                "metadata": {"tags": ["security", "cybersecurity", "privacy"], "author": "Security Team"}
            },
            {
                "id": "kb_10",
                "title": "DevOps Implementation Guide",
                "content": "DevOps is a set of practices that combines software development and IT operations. It aims to shorten the systems development life cycle and provide continuous delivery with high software quality. Key practices include CI/CD, infrastructure as code, and monitoring.",
                "source": "Tutorials & Examples",
                "category": "tutorials",
                "relevance_score": 0.86,
                "metadata": {"tags": ["devops", "CI/CD", "automation"], "author": "DevOps Team"}
            }
        ]

    async def search_knowledge_base(
        self,
        query: str,
        category: str = "all",
        max_results: int = 20
    ) -> List[Dict[str, Any]]:
        """Search the knowledge base"""
        logger.info(f"Searching knowledge base for: '{query}' in category: '{category}'")
        
        # Add to search history
        self.search_history.append({
            "query": query,
            "category": category,
            "timestamp": datetime.now().isoformat()
        })
        
        # Simulate search delay
        await asyncio.sleep(0.1)
        
        # Filter by category if specified
        if category.lower() != "all":
            filtered_kb = [item for item in self.knowledge_base if item["category"] == category]
        else:
            filtered_kb = self.knowledge_base
        
        # Simple keyword-based search
        query_lower = query.lower()
        results = []
        
        for item in filtered_kb:
            score = 0
            # Check title
            if query_lower in item["title"].lower():
                score += 0.8
            # Check content
            if query_lower in item["content"].lower():
                score += 0.6
            # Check tags
            for tag in item["metadata"].get("tags", []):
                if query_lower in tag.lower():
                    score += 0.4
            
            if score > 0:
                result = item.copy()
                result["relevance_score"] = min(score, 1.0)
                results.append(result)
        
        # Sort by relevance score
        results.sort(key=lambda x: x["relevance_score"], reverse=True)
        
        # Limit results
        results = results[:max_results]
        
        logger.info(f"Found {len(results)} results for query: '{query}'")
        return results

    async def get_knowledge_sources(self) -> List[Dict[str, Any]]:
        """Get available knowledge sources"""
        return self.knowledge_sources

# PS5 Document Processor
class PS5DocumentProcessor:
    def __init__(self):
        self.service_name = "PS5 Multilingual Document Processor"
        self.status = "active"
        self.processing_history = []
        self.supported_languages = self._initialize_supported_languages()

    def _initialize_supported_languages(self) -> List[Dict[str, Any]]:
        """Initialize supported languages"""
        return [
            {"code": "en", "name": "English", "confidence": 0.95},
            {"code": "es", "name": "Spanish", "confidence": 0.90},
            {"code": "fr", "name": "French", "confidence": 0.88},
            {"code": "de", "name": "German", "confidence": 0.85},
            {"code": "it", "name": "Italian", "confidence": 0.82},
            {"code": "pt", "name": "Portuguese", "confidence": 0.80},
            {"code": "ru", "name": "Russian", "confidence": 0.78},
            {"code": "zh", "name": "Chinese", "confidence": 0.75},
            {"code": "ja", "name": "Japanese", "confidence": 0.73},
            {"code": "ko", "name": "Korean", "confidence": 0.70}
        ]

    async def get_supported_languages(self) -> List[Dict[str, Any]]:
        """Get list of supported languages"""
        return self.supported_languages

    async def process_document(self, content: str, **kwargs) -> Dict[str, Any]:
        """Process a document"""
        logger.info(f"Processing document")
        
        start_time = time.time()
        
        # Simulate processing delay
        await asyncio.sleep(0.2)
        
        # Detect language (simplified)
        detected_language = "en"  # Default to English
        
        # Extract keywords
        keywords = self._extract_keywords(content)
        
        # Generate summary
        summary = self._generate_summary(content)
        
        # Analyze sentiment
        sentiment = self._analyze_sentiment(content)
        
        processing_time = time.time() - start_time
        
        return {
            "status": "completed",
            "result": {
                "id": f"doc_{len(self.processing_history) + 1}",
                "original_text": content,
                "processed_text": content,
                "language": detected_language,
                "confidence": 0.85,
                "summary": summary,
                "keywords": keywords,
                "sentiment": sentiment,
                "processing_time": processing_time,
                "metadata": {
                    "word_count": len(content.split()),
                    "character_count": len(content)
                }
            },
            "timestamp": datetime.now().isoformat()
        }

    def _extract_keywords(self, text: str) -> List[str]:
        """Extract keywords from text"""
        words = text.lower().split()
        word_freq = {}
        stop_words = {"the", "and", "or", "but", "in", "on", "at", "to", "for", "of", "with", "by"}
        
        for word in words:
            if word not in stop_words and len(word) > 3:
                word_freq[word] = word_freq.get(word, 0) + 1
        
        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        return [word for word, freq in sorted_words[:5]]

    def _generate_summary(self, text: str) -> str:
        """Generate a summary of the text"""
        sentences = text.split('.')
        if len(sentences) <= 2:
            return text
        summary_sentences = [sentences[0], sentences[-1]]
        return '. '.join(summary_sentences) + '.'

    def _analyze_sentiment(self, text: str) -> str:
        """Analyze sentiment of the text"""
        text_lower = text.lower()
        positive_words = {"good", "great", "excellent", "amazing", "wonderful"}
        negative_words = {"bad", "terrible", "awful", "horrible", "worst"}
        
        positive_count = sum(1 for word in positive_words if word in text_lower)
        negative_count = sum(1 for word in negative_words if word in text_lower)
        
        if positive_count > negative_count:
            return "positive"
        elif negative_count > positive_count:
            return "negative"
        else:
            return "neutral"

# PS6 Audio Processor
class PS6AudioProcessor:
    def __init__(self):
        self.service_name = "PS6 Speaker Identification System"
        self.status = "active"
        self.processing_history = []
        self.supported_formats = self._initialize_supported_formats()

    def _initialize_supported_formats(self) -> List[Dict[str, Any]]:
        """Initialize supported audio formats"""
        return [
            {"format": "wav", "description": "Waveform Audio File Format", "supported": True},
            {"format": "mp3", "description": "MPEG Audio Layer III", "supported": True},
            {"format": "m4a", "description": "MPEG-4 Audio", "supported": True},
            {"format": "flac", "description": "Free Lossless Audio Codec", "supported": True},
            {"format": "ogg", "description": "Ogg Vorbis", "supported": True}
        ]

    async def get_supported_formats(self) -> List[Dict[str, Any]]:
        """Get list of supported audio formats"""
        return self.supported_formats

    async def process_audio(self, audio_data: str, **kwargs) -> Dict[str, Any]:
        """Process audio file"""
        logger.info(f"Processing audio file")
        
        start_time = time.time()
        
        # Simulate processing delay
        await asyncio.sleep(0.3)
        
        processing_time = time.time() - start_time
        
        return {
            "status": "completed",
            "result": {
                "id": f"audio_{len(self.processing_history) + 1}",
                "transcription": "This is a sample transcription of the audio content.",
                "speakers": [
                    {"id": "speaker_1", "name": "Speaker 1", "duration": 30.5, "confidence": 0.92},
                    {"id": "speaker_2", "name": "Speaker 2", "duration": 25.2, "confidence": 0.88}
                ],
                "sentiment": "neutral",
                "processing_time": processing_time,
                "metadata": {
                    "audio_format": "wav",
                    "duration": 55.7,
                    "sample_rate": 44100
                }
            },
            "timestamp": datetime.now().isoformat()
        }

# Create service instances
ps4_rag_service = PS4RAGService()
ps5_document_processor = PS5DocumentProcessor()
ps6_audio_processor = PS6AudioProcessor()

# Create FastAPI app
app = FastAPI(
    title="Medora AI - Enhanced RAG System",
    description="Advanced RAG system with multi-provider AI integration",
    version="2.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include enhanced RAG routes
app.include_router(enhanced_rag_router)

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except:
                pass

manager = ConnectionManager()

# Health check endpoint
@app.get("/health")
async def health_check():
        return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "services": {
            "ps4": ps4_rag_service.status,
            "ps5": ps5_document_processor.status,
            "ps6": ps6_audio_processor.status
        }
    }

# WebSocket endpoint
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            # Echo back the message
            await manager.send_personal_message(f"Message received: {data}", websocket)
    except WebSocketDisconnect:
        manager.disconnect(websocket)

# PS4 endpoints
@app.post("/api/ps4-ps5-ps6/ps4/search")
async def ps4_search_knowledge_base(
    query_data: Dict[str, Any],
    current_user = Depends(get_current_user)
) -> Dict[str, Any]:
    """Search PS4 knowledge base"""
    try:
        query = query_data.get("query", "")
        category = query_data.get("category", "all")
        max_results = query_data.get("max_results", 20)
        
        results = await ps4_rag_service.search_knowledge_base(query, category, max_results)
        
        return {
            "status": "success",
            "results": results,
            "total_count": len(results),
            "query": query,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"PS4 search error: {e}")
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")

@app.get("/api/ps4-ps5-ps6/ps4/sources")
async def ps4_get_knowledge_sources(
    current_user = Depends(get_current_user)
) -> Dict[str, Any]:
    """Get PS4 knowledge sources"""
    try:
        sources = await ps4_rag_service.get_knowledge_sources()
        
        return {
            "status": "success",
            "sources": sources,
            "total_count": len(sources),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"PS4 sources error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get sources: {str(e)}")

# PS5 endpoints
@app.post("/api/ps4-ps5-ps6/ps5/process-document")
async def ps5_process_document(
    document_data: Dict[str, Any],
    current_user = Depends(get_current_user)
) -> Dict[str, Any]:
    """Process PS5 document"""
    try:
        content = document_data.get("content", "")
        document_type = document_data.get("document_type", "text")
        target_language = document_data.get("target_language")
        
        result = await ps5_document_processor.process_document(
            content=content,
            document_type=document_type,
            target_language=target_language
        )
        
        return result
    except Exception as e:
        logger.error(f"PS5 document processing error: {e}")
        raise HTTPException(status_code=500, detail=f"Document processing failed: {str(e)}")

@app.get("/api/ps4-ps5-ps6/ps5/languages")
async def ps5_get_supported_languages(
    current_user = Depends(get_current_user)
) -> Dict[str, Any]:
    """Get PS5 supported languages"""
    try:
        languages = await ps5_document_processor.get_supported_languages()
        
        return {
            "status": "success",
            "languages": languages,
            "total_count": len(languages),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"PS5 languages error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get languages: {str(e)}")

# PS6 endpoints
@app.post("/api/ps4-ps5-ps6/ps6/process-audio")
async def ps6_process_audio(
    audio_data: Dict[str, Any],
    current_user = Depends(get_current_user)
) -> Dict[str, Any]:
    """Process PS6 audio"""
    try:
        audio_content = audio_data.get("audio_data", "")
        audio_format = audio_data.get("audio_format", "wav")
        
        result = await ps6_audio_processor.process_audio(
            audio_data=audio_content,
            audio_format=audio_format
        )
        
        return result
    except Exception as e:
        logger.error(f"PS6 audio processing error: {e}")
        raise HTTPException(status_code=500, detail=f"Audio processing failed: {str(e)}")

@app.get("/api/ps4-ps5-ps6/ps6/formats")
async def ps6_get_supported_formats(
    current_user = Depends(get_current_user)
) -> Dict[str, Any]:
    """Get PS6 supported audio formats"""
    try:
        formats = await ps6_audio_processor.get_supported_formats()
        
        return {
            "status": "success",
            "formats": formats,
            "total_count": len(formats),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"PS6 formats error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get formats: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    ) 