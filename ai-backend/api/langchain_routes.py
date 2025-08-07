"""
LangChain API Routes - Advanced AI Capabilities
Provides REST API endpoints for LangChain-powered features
"""

from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from typing import List, Optional, Dict, Any
import structlog
from pydantic import BaseModel

from app.services.langchain_integration_service import LangChainIntegrationService
from app.core.auth import get_current_user
from app.models.user import User

logger = structlog.get_logger()
router = APIRouter(prefix="/api/langchain", tags=["LangChain Integration"])

# Pydantic models for API
class LangChainQueryRequest(BaseModel):
    query: str
    chain_type: Optional[str] = "medical_analysis"
    context: Optional[str] = ""
    use_agent: bool = False
    agent_type: Optional[str] = "medical_expert"

class LangChainDocumentRequest(BaseModel):
    content: str
    languages: List[str] = ["en"]
    analysis_type: str = "content_analysis"
    include_summary: bool = True
    include_sentiment: bool = True

class LangChainSpeakerRequest(BaseModel):
    transcription: str
    audio_context: Optional[str] = ""
    analysis_type: str = "audio_analysis"
    include_sentiment: bool = True
    include_translation: bool = False

class LangChainResponse(BaseModel):
    result: Dict[str, Any]
    chain_used: str
    agent_used: Optional[str] = None
    processing_time_ms: float
    confidence: float
    metadata: Dict[str, Any]

# Dependency to get LangChain service
async def get_langchain_service() -> LangChainIntegrationService:
    service = LangChainIntegrationService()
    await service.initialize()
    return service

@router.get("/status")
async def get_langchain_status(
    current_user: User = Depends(get_current_user),
    langchain_service: LangChainIntegrationService = Depends(get_langchain_service)
):
    """Get LangChain service status and capabilities"""
    try:
        status = langchain_service.get_service_status()
        return {
            "status": "success",
            "data": status,
            "message": "LangChain service status retrieved successfully"
        }
    except Exception as e:
        logger.error("Failed to get LangChain status", error=str(e))
        raise HTTPException(status_code=500, detail=f"Failed to get LangChain status: {str(e)}")

@router.post("/query", response_model=LangChainResponse)
async def langchain_query(
    request: LangChainQueryRequest,
    current_user: User = Depends(get_current_user),
    langchain_service: LangChainIntegrationService = Depends(get_langchain_service)
):
    """Execute LangChain query with chains or agents"""
    try:
        import time
        start_time = time.time()
        
        if request.use_agent:
            # Use agent-based processing
            if request.agent_type == "medical_expert":
                result = await langchain_service.run_medical_agent(request.query)
                agent_used = "medical_expert"
            elif request.agent_type == "document_processor":
                result = await langchain_service.run_document_agent(request.query)
                agent_used = "document_processor"
            else:
                raise HTTPException(status_code=400, detail=f"Unknown agent type: {request.agent_type}")
            
            processing_time_ms = (time.time() - start_time) * 1000
            
            return LangChainResponse(
                result={"response": result},
                chain_used="agent",
                agent_used=agent_used,
                processing_time_ms=processing_time_ms,
                confidence=0.85,
                metadata={"query_type": "agent", "agent_type": request.agent_type}
            )
        else:
            # Use chain-based processing
            if request.chain_type == "medical_analysis":
                result = await langchain_service.analyze_symptoms_with_langchain(
                    request.query, request.context
                )
                chain_used = "medical_analysis"
            elif request.chain_type == "document_processing":
                result = await langchain_service.process_document_with_langchain(
                    request.query, ["en"]
                )
                chain_used = "document_processing"
            elif request.chain_type == "speaker_analysis":
                result = await langchain_service.analyze_speakers_with_langchain(
                    request.query, request.context
                )
                chain_used = "speaker_analysis"
            else:
                raise HTTPException(status_code=400, detail=f"Unknown chain type: {request.chain_type}")
            
            processing_time_ms = (time.time() - start_time) * 1000
            
            return LangChainResponse(
                result=result,
                chain_used=chain_used,
                processing_time_ms=processing_time_ms,
                confidence=result.get("confidence", 0.8),
                metadata={"query_type": "chain", "chain_type": request.chain_type}
            )
            
    except Exception as e:
        logger.error("LangChain query failed", error=str(e), user_id=current_user.id)
        raise HTTPException(status_code=500, detail=f"LangChain query failed: {str(e)}")

@router.post("/document/analyze", response_model=LangChainResponse)
async def analyze_document_with_langchain(
    request: LangChainDocumentRequest,
    current_user: User = Depends(get_current_user),
    langchain_service: LangChainIntegrationService = Depends(get_langchain_service)
):
    """Analyze document using LangChain document processing"""
    try:
        import time
        start_time = time.time()
        
        result = await langchain_service.process_document_with_langchain(
            request.content, request.languages
        )
        
        processing_time_ms = (time.time() - start_time) * 1000
        
        return LangChainResponse(
            result=result,
            chain_used="document_processing",
            processing_time_ms=processing_time_ms,
            confidence=result.get("confidence", 0.8),
            metadata={
                "analysis_type": request.analysis_type,
                "languages": request.languages,
                "include_summary": request.include_summary,
                "include_sentiment": request.include_sentiment
            }
        )
        
    except Exception as e:
        logger.error("Document analysis failed", error=str(e), user_id=current_user.id)
        raise HTTPException(status_code=500, detail=f"Document analysis failed: {str(e)}")

@router.post("/speaker/analyze", response_model=LangChainResponse)
async def analyze_speakers_with_langchain(
    request: LangChainSpeakerRequest,
    current_user: User = Depends(get_current_user),
    langchain_service: LangChainIntegrationService = Depends(get_langchain_service)
):
    """Analyze speakers using LangChain speaker analysis"""
    try:
        import time
        start_time = time.time()
        
        result = await langchain_service.analyze_speakers_with_langchain(
            request.transcription, request.audio_context
        )
        
        processing_time_ms = (time.time() - start_time) * 1000
        
        return LangChainResponse(
            result=result,
            chain_used="speaker_analysis",
            processing_time_ms=processing_time_ms,
            confidence=result.get("confidence", 0.8),
            metadata={
                "analysis_type": request.analysis_type,
                "include_sentiment": request.include_sentiment,
                "include_translation": request.include_translation
            }
        )
        
    except Exception as e:
        logger.error("Speaker analysis failed", error=str(e), user_id=current_user.id)
        raise HTTPException(status_code=500, detail=f"Speaker analysis failed: {str(e)}")

@router.post("/medical/analyze", response_model=LangChainResponse)
async def analyze_medical_with_langchain(
    request: LangChainQueryRequest,
    current_user: User = Depends(get_current_user),
    langchain_service: LangChainIntegrationService = Depends(get_langchain_service)
):
    """Analyze medical symptoms using LangChain medical analysis"""
    try:
        import time
        start_time = time.time()
        
        result = await langchain_service.analyze_symptoms_with_langchain(
            request.query, request.context
        )
        
        processing_time_ms = (time.time() - start_time) * 1000
        
        return LangChainResponse(
            result=result,
            chain_used="medical_analysis",
            processing_time_ms=processing_time_ms,
            confidence=result.get("confidence", 0.8),
            metadata={"query_type": "medical", "context": request.context}
        )
        
    except Exception as e:
        logger.error("Medical analysis failed", error=str(e), user_id=current_user.id)
        raise HTTPException(status_code=500, detail=f"Medical analysis failed: {str(e)}")

@router.get("/capabilities")
async def get_langchain_capabilities(
    current_user: User = Depends(get_current_user),
    langchain_service: LangChainIntegrationService = Depends(get_langchain_service)
):
    """Get available LangChain capabilities"""
    try:
        status = langchain_service.get_service_status()
        
        capabilities = {
            "chains": {
                "medical_analysis": "Analyze medical symptoms and conditions",
                "document_processing": "Process and analyze documents",
                "speaker_analysis": "Analyze audio and speaker identification",
                "conversation": "Conversational AI with memory",
                "retrieval_qa": "Question answering with document retrieval",
                "summarization": "Document and content summarization",
                "translation": "Multi-language translation",
                "sentiment_analysis": "Sentiment analysis of text"
            },
            "agents": {
                "medical_expert": "Medical expert agent with specialized tools",
                "document_processor": "Document processing agent",
                "speaker_analyzer": "Speaker analysis agent",
                "zero_shot": "Zero-shot reasoning agent",
                "conversational": "Conversational agent with memory"
            },
            "tools": {
                "symptom_analyzer": "Medical symptom analysis",
                "drug_interaction_checker": "Drug interaction checking",
                "medical_knowledge_search": "Medical knowledge base search",
                "document_analyzer": "Document content analysis",
                "language_detector": "Language detection",
                "content_summarizer": "Content summarization",
                "speaker_analyzer": "Speaker identification and analysis",
                "transcription_processor": "Audio transcription processing",
                "sentiment_analyzer": "Sentiment analysis"
            },
            "vector_stores": {
                "medical": "Medical knowledge vector store",
                "documents": "Document vector store"
            },
            "memory_systems": {
                "conversation": "Conversation memory",
                "medical": "Medical analysis memory",
                "document": "Document processing memory"
            }
        }
        
        return {
            "status": "success",
            "data": {
                "capabilities": capabilities,
                "service_status": status
            },
            "message": "LangChain capabilities retrieved successfully"
        }
        
    except Exception as e:
        logger.error("Failed to get LangChain capabilities", error=str(e))
        raise HTTPException(status_code=500, detail=f"Failed to get LangChain capabilities: {str(e)}")

@router.post("/upload/document")
async def upload_document_for_langchain(
    file: UploadFile = File(...),
    analysis_type: str = Query("content_analysis"),
    current_user: User = Depends(get_current_user),
    langchain_service: LangChainIntegrationService = Depends(get_langchain_service)
):
    """Upload document for LangChain processing"""
    try:
        # Read file content
        content = await file.read()
        
        # Convert to text (simplified - in production would handle different file types)
        if file.filename.endswith('.txt'):
            text_content = content.decode('utf-8')
        elif file.filename.endswith('.pdf'):
            # In production, use PyPDFLoader
            text_content = f"PDF content from {file.filename} (placeholder)"
        else:
            text_content = content.decode('utf-8', errors='ignore')
        
        # Process with LangChain
        result = await langchain_service.process_document_with_langchain(
            text_content, ["en"]
        )
        
        return {
            "status": "success",
            "data": {
                "filename": file.filename,
                "analysis_result": result,
                "analysis_type": analysis_type
            },
            "message": "Document processed successfully with LangChain"
        }
        
    except Exception as e:
        logger.error("Document upload processing failed", error=str(e), user_id=current_user.id)
        raise HTTPException(status_code=500, detail=f"Document processing failed: {str(e)}")

@router.get("/performance/metrics")
async def get_langchain_performance_metrics(
    current_user: User = Depends(get_current_user),
    langchain_service: LangChainIntegrationService = Depends(get_langchain_service)
):
    """Get LangChain performance metrics"""
    try:
        # In production, this would return actual performance metrics
        metrics = {
            "total_queries": 0,
            "average_response_time_ms": 0,
            "success_rate": 1.0,
            "chain_usage": {},
            "agent_usage": {},
            "error_rate": 0.0,
            "uptime_percentage": 100.0
        }
        
        return {
            "status": "success",
            "data": metrics,
            "message": "Performance metrics retrieved successfully"
        }
        
    except Exception as e:
        logger.error("Failed to get performance metrics", error=str(e))
        raise HTTPException(status_code=500, detail=f"Failed to get performance metrics: {str(e)}") 