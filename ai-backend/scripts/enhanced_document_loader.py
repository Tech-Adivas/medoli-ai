#!/usr/bin/env python3
"""
Enhanced RAG Document Loader with Multi-Provider AI Integration
Supports any document type and external AI providers for query processing
"""

import asyncio
import json
import time
import hashlib
import aiohttp
import aiofiles
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
import structlog
from dataclasses import dataclass
from enum import Enum
import os
import sys
import mimetypes
import base64

# Add the parent directory to the path
sys.path.append(str(Path(__file__).parent.parent))

from app.services.advanced_rag_simple import AdvancedRAGService, DocumentType, AdvancedRAGQuery

logger = structlog.get_logger()

# Enhanced Document Types
class EnhancedDocumentType(Enum):
    """Enhanced document types supporting any file format"""
    # Text-based documents
    TEXT = "text"
    PDF = "pdf"
    DOCX = "docx"
    DOC = "doc"
    RTF = "rtf"
    TXT = "txt"
    MD = "markdown"
    HTML = "html"
    XML = "xml"
    JSON = "json"
    CSV = "csv"
    TSV = "tsv"
    
    # Image documents
    IMAGE = "image"
    JPG = "jpg"
    JPEG = "jpeg"
    PNG = "png"
    GIF = "gif"
    BMP = "bmp"
    TIFF = "tiff"
    WEBP = "webp"
    SVG = "svg"
    
    # Audio documents
    AUDIO = "audio"
    MP3 = "mp3"
    WAV = "wav"
    FLAC = "flac"
    AAC = "aac"
    OGG = "ogg"
    M4A = "m4a"
    
    # Video documents
    VIDEO = "video"
    MP4 = "mp4"
    AVI = "avi"
    MOV = "mov"
    WMV = "wmv"
    FLV = "flv"
    WEBM = "webm"
    MKV = "mkv"
    
    # Archive documents
    ARCHIVE = "archive"
    ZIP = "zip"
    RAR = "rar"
    TAR = "tar"
    GZ = "gz"
    BZ2 = "bz2"
    SEVENZ = "7z"
    
    # Code documents
    CODE = "code"
    PY = "python"
    JS = "javascript"
    TS = "typescript"
    JAVA = "java"
    CPP = "cpp"
    C = "c"
    CS = "csharp"
    PHP = "php"
    RB = "ruby"
    GO = "go"
    RS = "rust"
    SWIFT = "swift"
    KT = "kotlin"
    SCALA = "scala"
    
    # Data documents
    DATA = "data"
    XLSX = "xlsx"
    XLS = "xls"
    DB = "database"
    SQL = "sql"
    YAML = "yaml"
    YML = "yml"
    TOML = "toml"
    INI = "ini"
    CONF = "conf"
    
    # Presentation documents
    PRESENTATION = "presentation"
    PPTX = "pptx"
    PPT = "ppt"
    KEY = "key"
    ODP = "odp"
    
    # Unknown/Generic
    UNKNOWN = "unknown"
    BINARY = "binary"

@dataclass
class DocumentSource:
    """Enhanced document source configuration"""
    name: str
    source_type: str  # "upload", "local", "cloud", "web", "ai_provider"
    path: str
    metadata: Dict[str, Any] = None
    priority: int = 1
    ai_provider: str = None  # For AI provider queries

@dataclass
class DocumentLoadResult:
    """Result of document loading operation"""
    source_name: str
    source_type: str
    documents_added: int
    chunks_created: int
    processing_time_ms: float
    success: bool
    error_message: str = ""
    document_ids: List[str] = None
    ai_provider_responses: List[Dict] = None

@dataclass
class AIProviderQuery:
    """AI Provider query configuration"""
    provider: str  # "openai", "anthropic", "google", "cohere", "mistral"
    query: str
    model: str = None
    max_tokens: int = 1000
    temperature: float = 0.7
    context: Dict[str, Any] = None

class EnhancedDocumentLoader:
    """Enhanced document loader with AI provider integration"""
    
    def __init__(self, rag_service: AdvancedRAGService):
        self.rag_service = rag_service
        self.results: List[DocumentLoadResult] = []
        
        # AI Provider configurations
        self.ai_providers = {
            "openai": {
                "base_url": "https://api.openai.com/v1",
                "models": ["gpt-4", "gpt-3.5-turbo", "gpt-4-turbo"],
                "api_key_env": "OPENAI_API_KEY"
            },
            "anthropic": {
                "base_url": "https://api.anthropic.com",
                "models": ["claude-3-sonnet", "claude-3-haiku", "claude-3-opus"],
                "api_key_env": "ANTHROPIC_API_KEY"
            },
            "google": {
                "base_url": "https://generativelanguage.googleapis.com/v1beta",
                "models": ["gemini-1.5-pro", "gemini-1.5-flash", "gemini-2.0"],
                "api_key_env": "GOOGLE_API_KEY"
            },
            "cohere": {
                "base_url": "https://api.cohere.ai/v1",
                "models": ["command", "command-light", "command-nightly"],
                "api_key_env": "COHERE_API_KEY"
            },
            "mistral": {
                "base_url": "https://api.mistral.ai/v1",
                "models": ["mistral-large", "mistral-medium", "mistral-small"],
                "api_key_env": "MISTRAL_API_KEY"
            }
        }
        
        # Sample documents for different domains
        self.sample_documents = {
            "medical": [
                {
                    "title": "Medical AI Applications",
                    "content": """
                    Medical AI systems are revolutionizing healthcare by providing:
                    1. Diagnostic assistance through image analysis
                    2. Drug discovery and development
                    3. Personalized treatment recommendations
                    4. Predictive analytics for patient outcomes
                    5. Automated medical documentation
                    
                    These systems use machine learning algorithms trained on vast amounts of medical data
                    to assist healthcare professionals in making more accurate diagnoses and treatment decisions.
                    """,
                    "type": DocumentType.TEXT,
                    "metadata": {"domain": "medical", "category": "AI", "specialty": "general"}
                }
            ],
            "technology": [
                {
                    "title": "Retrieval-Augmented Generation",
                    "content": """
                    Retrieval-Augmented Generation (RAG) is an AI framework that combines document
                    retrieval with text generation. It works by:
                    
                    1. Retrieving relevant documents from a knowledge base
                    2. Using the retrieved context to generate accurate responses
                    3. Providing source citations for transparency
                    4. Enabling real-time knowledge updates
                    
                    RAG systems are particularly useful for applications requiring up-to-date
                    information and factual accuracy.
                    """,
                    "type": DocumentType.TEXT,
                    "metadata": {"domain": "technology", "category": "AI", "specialty": "NLP"}
                }
            ]
        }
    
    def detect_document_type(self, file_path: Path) -> EnhancedDocumentType:
        """Detect document type from file extension and content"""
        try:
            # Get file extension
            extension = file_path.suffix.lower().lstrip('.')
            
            # Check if extension exists in EnhancedDocumentType
            for doc_type in EnhancedDocumentType:
                if doc_type.value == extension:
                    return doc_type
            
            # Fallback to MIME type detection
            mime_type, _ = mimetypes.guess_type(str(file_path))
            if mime_type:
                if mime_type.startswith('text/'):
                    return EnhancedDocumentType.TEXT
                elif mime_type.startswith('image/'):
                    return EnhancedDocumentType.IMAGE
                elif mime_type.startswith('audio/'):
                    return EnhancedDocumentType.AUDIO
                elif mime_type.startswith('video/'):
                    return EnhancedDocumentType.VIDEO
                elif mime_type.startswith('application/'):
                    if 'pdf' in mime_type:
                        return EnhancedDocumentType.PDF
                    elif 'word' in mime_type or 'document' in mime_type:
                        return EnhancedDocumentType.DOCX
                    elif 'excel' in mime_type or 'spreadsheet' in mime_type:
                        return EnhancedDocumentType.XLSX
                    elif 'powerpoint' in mime_type or 'presentation' in mime_type:
                        return EnhancedDocumentType.PPTX
                    elif 'zip' in mime_type or 'compressed' in mime_type:
                        return EnhancedDocumentType.ARCHIVE
            
            # Default to unknown
            return EnhancedDocumentType.UNKNOWN
            
        except Exception as e:
            logger.error(f"Error detecting document type for {file_path}: {e}")
            return EnhancedDocumentType.UNKNOWN
    
    async def extract_text_from_document(self, file_path: Path, doc_type: EnhancedDocumentType) -> str:
        """Extract text content from any document type"""
        try:
            if doc_type in [EnhancedDocumentType.TEXT, EnhancedDocumentType.TXT, EnhancedDocumentType.MD, 
                           EnhancedDocumentType.HTML, EnhancedDocumentType.XML, EnhancedDocumentType.JSON, 
                           EnhancedDocumentType.CSV, EnhancedDocumentType.TSV, EnhancedDocumentType.YAML, 
                           EnhancedDocumentType.YML, EnhancedDocumentType.TOML, EnhancedDocumentType.INI, 
                           EnhancedDocumentType.CONF, EnhancedDocumentType.SQL]:
                # Text-based documents
                async with aiofiles.open(file_path, 'r', encoding='utf-8') as f:
                    content = await f.read()
                return content
                
            elif doc_type == EnhancedDocumentType.PDF:
                # PDF documents
                return await self._extract_text_from_pdf(file_path)
                
            elif doc_type in [EnhancedDocumentType.DOCX, EnhancedDocumentType.DOC]:
                # Word documents
                return await self._extract_text_from_docx(file_path)
                
            elif doc_type in [EnhancedDocumentType.XLSX, EnhancedDocumentType.XLS]:
                # Excel documents
                return await self._extract_text_from_excel(file_path)
                
            elif doc_type in [EnhancedDocumentType.PPTX, EnhancedDocumentType.PPT]:
                # PowerPoint documents
                return await self._extract_text_from_powerpoint(file_path)
                
            elif doc_type in [EnhancedDocumentType.IMAGE, EnhancedDocumentType.JPG, EnhancedDocumentType.JPEG, 
                             EnhancedDocumentType.PNG, EnhancedDocumentType.GIF, EnhancedDocumentType.BMP, 
                             EnhancedDocumentType.TIFF, EnhancedDocumentType.WEBP, EnhancedDocumentType.SVG]:
                # Image documents - use OCR or AI vision
                return await self._extract_text_from_image(file_path)
                
            elif doc_type in [EnhancedDocumentType.AUDIO, EnhancedDocumentType.MP3, EnhancedDocumentType.WAV, 
                             EnhancedDocumentType.FLAC, EnhancedDocumentType.AAC, EnhancedDocumentType.OGG, 
                             EnhancedDocumentType.M4A]:
                # Audio documents - use speech-to-text
                return await self._extract_text_from_audio(file_path)
                
            elif doc_type in [EnhancedDocumentType.VIDEO, EnhancedDocumentType.MP4, EnhancedDocumentType.AVI, 
                             EnhancedDocumentType.MOV, EnhancedDocumentType.WMV, EnhancedDocumentType.FLV, 
                             EnhancedDocumentType.WEBM, EnhancedDocumentType.MKV]:
                # Video documents - extract audio and convert to text
                return await self._extract_text_from_video(file_path)
                
            elif doc_type in [EnhancedDocumentType.CODE, EnhancedDocumentType.PY, EnhancedDocumentType.JS, 
                             EnhancedDocumentType.TS, EnhancedDocumentType.JAVA, EnhancedDocumentType.CPP, 
                             EnhancedDocumentType.C, EnhancedDocumentType.CS, EnhancedDocumentType.PHP, 
                             EnhancedDocumentType.RB, EnhancedDocumentType.GO, EnhancedDocumentType.RS, 
                             EnhancedDocumentType.SWIFT, EnhancedDocumentType.KT, EnhancedDocumentType.SCALA]:
                # Code documents
                async with aiofiles.open(file_path, 'r', encoding='utf-8') as f:
                    content = await f.read()
                return f"Code file: {file_path.name}\n\n{content}"
                
            else:
                # Unknown or binary documents
                return f"Binary document: {file_path.name} (Type: {doc_type.value})"
                
        except Exception as e:
            logger.error(f"Error extracting text from {file_path}: {e}")
            return f"Error extracting content from {file_path.name}: {str(e)}"
    
    async def _extract_text_from_pdf(self, file_path: Path) -> str:
        """Extract text from PDF using PyPDF2 or similar"""
        try:
            import PyPDF2
            text = ""
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
            return text
        except ImportError:
            return f"PDF content from {file_path.name} (PyPDF2 not available)"
        except Exception as e:
            return f"Error extracting PDF text: {str(e)}"
    
    async def _extract_text_from_docx(self, file_path: Path) -> str:
        """Extract text from DOCX using python-docx"""
        try:
            from docx import Document
            doc = Document(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text
        except ImportError:
            return f"DOCX content from {file_path.name} (python-docx not available)"
        except Exception as e:
            return f"Error extracting DOCX text: {str(e)}"
    
    async def _extract_text_from_excel(self, file_path: Path) -> str:
        """Extract text from Excel using pandas"""
        try:
            import pandas as pd
            df = pd.read_excel(file_path)
            return df.to_string()
        except ImportError:
            return f"Excel content from {file_path.name} (pandas not available)"
        except Exception as e:
            return f"Error extracting Excel text: {str(e)}"
    
    async def _extract_text_from_powerpoint(self, file_path: Path) -> str:
        """Extract text from PowerPoint"""
        try:
            from pptx import Presentation
            prs = Presentation(file_path)
            text = ""
            for slide in prs.slides:
                for shape in slide.shapes:
                    if hasattr(shape, "text"):
                        text += shape.text + "\n"
            return text
        except ImportError:
            return f"PowerPoint content from {file_path.name} (python-pptx not available)"
        except Exception as e:
            return f"Error extracting PowerPoint text: {str(e)}"
    
    async def _extract_text_from_image(self, file_path: Path) -> str:
        """Extract text from image using OCR or AI vision"""
        try:
            # Try OCR first
            import pytesseract
            from PIL import Image
            image = Image.open(file_path)
            text = pytesseract.image_to_string(image)
            if text.strip():
                return f"Image OCR text from {file_path.name}:\n{text}"
        except ImportError:
            pass
        
        # Fallback to AI vision description
        return f"Image file: {file_path.name} (OCR/AI vision processing required)"
    
    async def _extract_text_from_audio(self, file_path: Path) -> str:
        """Extract text from audio using speech-to-text"""
        try:
            import speech_recognition as sr
            recognizer = sr.Recognizer()
            with sr.AudioFile(str(file_path)) as source:
                audio = recognizer.record(source)
                text = recognizer.recognize_google(audio)
                return f"Audio transcription from {file_path.name}:\n{text}"
        except ImportError:
            return f"Audio file: {file_path.name} (speech recognition processing required)"
        except Exception as e:
            return f"Error transcribing audio: {str(e)}"
    
    async def _extract_text_from_video(self, file_path: Path) -> str:
        """Extract text from video (extract audio first, then transcribe)"""
        return f"Video file: {file_path.name} (video processing and transcription required)"
    
    async def query_ai_provider(self, ai_query: AIProviderQuery) -> Dict[str, Any]:
        """Query external AI provider"""
        try:
            provider_config = self.ai_providers.get(ai_query.provider)
            if not provider_config:
                raise ValueError(f"Unknown AI provider: {ai_query.provider}")
            
            api_key = os.getenv(provider_config["api_key_env"])
            if not api_key:
                raise ValueError(f"API key not found for {ai_query.provider}")
            
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }
            
            if ai_query.provider == "openai":
                return await self._query_openai(ai_query, headers)
            elif ai_query.provider == "anthropic":
                return await self._query_anthropic(ai_query, headers)
            elif ai_query.provider == "google":
                return await self._query_google(ai_query, headers)
            elif ai_query.provider == "cohere":
                return await self._query_cohere(ai_query, headers)
            elif ai_query.provider == "mistral":
                return await self._query_mistral(ai_query, headers)
            else:
                raise ValueError(f"Unsupported AI provider: {ai_query.provider}")
                
        except Exception as e:
            logger.error(f"AI provider query failed: {e}")
            return {
                "error": str(e),
                "provider": ai_query.provider,
                "query": ai_query.query
            }
    
    async def _query_openai(self, ai_query: AIProviderQuery, headers: Dict) -> Dict[str, Any]:
        """Query OpenAI API"""
        async with aiohttp.ClientSession() as session:
            url = f"{self.ai_providers['openai']['base_url']}/chat/completions"
            data = {
                "model": ai_query.model or "gpt-3.5-turbo",
                "messages": [{"role": "user", "content": ai_query.query}],
                "max_tokens": ai_query.max_tokens,
                "temperature": ai_query.temperature
            }
            
            async with session.post(url, json=data, headers=headers) as response:
                if response.status == 200:
                    result = await response.json()
                    return {
                        "content": result["choices"][0]["message"]["content"],
                        "provider": "openai",
                        "model": ai_query.model,
                        "tokens_used": result.get("usage", {}).get("total_tokens")
                    }
                else:
                    raise Exception(f"OpenAI API error: {response.status}")
    
    async def _query_anthropic(self, ai_query: AIProviderQuery, headers: Dict) -> Dict[str, Any]:
        """Query Anthropic API"""
        async with aiohttp.ClientSession() as session:
            url = f"{self.ai_providers['anthropic']['base_url']}/messages"
            data = {
                "model": ai_query.model or "claude-3-sonnet-20240229",
                "max_tokens": ai_query.max_tokens,
                "messages": [{"role": "user", "content": ai_query.query}]
            }
            
            async with session.post(url, json=data, headers=headers) as response:
                if response.status == 200:
                    result = await response.json()
                    return {
                        "content": result["content"][0]["text"],
                        "provider": "anthropic",
                        "model": ai_query.model,
                        "tokens_used": result.get("usage", {}).get("input_tokens")
                    }
                else:
                    raise Exception(f"Anthropic API error: {response.status}")
    
    async def _query_google(self, ai_query: AIProviderQuery, headers: Dict) -> Dict[str, Any]:
        """Query Google AI API"""
        async with aiohttp.ClientSession() as session:
            url = f"{self.ai_providers['google']['base_url']}/models/{ai_query.model or 'gemini-1.5-pro'}:generateContent"
            data = {
                "contents": [{"parts": [{"text": ai_query.query}]}]
            }
            
            async with session.post(url, json=data, headers=headers) as response:
                if response.status == 200:
                    result = await response.json()
                    return {
                        "content": result["candidates"][0]["content"]["parts"][0]["text"],
                        "provider": "google",
                        "model": ai_query.model
                    }
                else:
                    raise Exception(f"Google AI API error: {response.status}")
    
    async def _query_cohere(self, ai_query: AIProviderQuery, headers: Dict) -> Dict[str, Any]:
        """Query Cohere API"""
        async with aiohttp.ClientSession() as session:
            url = f"{self.ai_providers['cohere']['base_url']}/generate"
            data = {
                "model": ai_query.model or "command",
                "prompt": ai_query.query,
                "max_tokens": ai_query.max_tokens,
                "temperature": ai_query.temperature
            }
            
            async with session.post(url, json=data, headers=headers) as response:
                if response.status == 200:
                    result = await response.json()
                    return {
                        "content": result["generations"][0]["text"],
                        "provider": "cohere",
                        "model": ai_query.model
                    }
                else:
                    raise Exception(f"Cohere API error: {response.status}")
    
    async def _query_mistral(self, ai_query: AIProviderQuery, headers: Dict) -> Dict[str, Any]:
        """Query Mistral API"""
        async with aiohttp.ClientSession() as session:
            url = f"{self.ai_providers['mistral']['base_url']}/chat/completions"
            data = {
                "model": ai_query.model or "mistral-large-latest",
                "messages": [{"role": "user", "content": ai_query.query}],
                "max_tokens": ai_query.max_tokens,
                "temperature": ai_query.temperature
            }
            
            async with session.post(url, json=data, headers=headers) as response:
                if response.status == 200:
                    result = await response.json()
                    return {
                        "content": result["choices"][0]["message"]["content"],
                        "provider": "mistral",
                        "model": ai_query.model
                    }
                else:
                    raise Exception(f"Mistral API error: {response.status}")
    
    async def load_all_documents_concurrent(self, sources: List[DocumentSource]) -> List[DocumentLoadResult]:
        """Load documents from all sources concurrently with AI provider integration"""
        logger.info(f"Starting enhanced document loading from {len(sources)} sources")
        
        # Group sources by type
        upload_sources = [s for s in sources if s.source_type == "upload"]
        local_sources = [s for s in sources if s.source_type == "local"]
        cloud_sources = [s for s in sources if s.source_type == "cloud"]
        web_sources = [s for s in sources if s.source_type == "web"]
        ai_sources = [s for s in sources if s.source_type == "ai_provider"]
        
        # Create tasks for concurrent execution
        tasks = []
        
        # Add sample documents
        tasks.append(self._load_sample_documents())
        
        # Add upload sources
        for source in upload_sources:
            tasks.append(self._load_from_upload_enhanced(source))
        
        # Add local storage sources
        for source in local_sources:
            tasks.append(self._load_from_local_storage_enhanced(source))
        
        # Add cloud storage sources
        for source in cloud_sources:
            tasks.append(self._load_from_cloud_storage(source))
        
        # Add web search sources
        for source in web_sources:
            tasks.append(self._load_from_web_search(source))
        
        # Add AI provider sources
        for source in ai_sources:
            tasks.append(self._load_from_ai_provider(source))
        
        # Execute all tasks concurrently
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Process results
        for result in results:
            if isinstance(result, DocumentLoadResult):
                self.results.append(result)
            elif isinstance(result, Exception):
                logger.error(f"Document loading failed: {result}")
                self.results.append(DocumentLoadResult(
                    source_name="unknown",
                    source_type="error",
                    documents_added=0,
                    chunks_created=0,
                    processing_time_ms=0,
                    success=False,
                    error_message=str(result)
                ))
        
        return self.results
    
    async def _load_sample_documents(self) -> DocumentLoadResult:
        """Load sample documents"""
        start_time = time.time()
        documents_added = 0
        chunks_created = 0
        document_ids = []
        
        try:
            for domain, docs in self.sample_documents.items():
                for doc in docs:
                    doc_id = await self.rag_service.add_document(
                        content=doc["content"],
                        document_type=DocumentType.TEXT,
                        metadata=doc["metadata"],
                        source_path=f"sample_{domain}_{doc['title'].lower().replace(' ', '_')}"
                    )
                    documents_added += 1
                    document_ids.append(doc_id)
                    
                    if doc_id in self.rag_service.document_index:
                        chunks_created += self.rag_service.document_index[doc_id]["chunk_count"]
            
            processing_time = (time.time() - start_time) * 1000
            
            return DocumentLoadResult(
                source_name="sample_documents",
                source_type="sample",
                documents_added=documents_added,
                chunks_created=chunks_created,
                processing_time_ms=processing_time,
                success=True,
                document_ids=document_ids
            )
            
        except Exception as e:
            return DocumentLoadResult(
                source_name="sample_documents",
                source_type="sample",
                documents_added=0,
                chunks_created=0,
                processing_time_ms=(time.time() - start_time) * 1000,
                success=False,
                error_message=str(e)
            )
    
    async def _load_from_upload_enhanced(self, source: DocumentSource) -> DocumentLoadResult:
        """Load documents from uploads with enhanced type support"""
        start_time = time.time()
        documents_added = 0
        chunks_created = 0
        document_ids = []
        
        try:
            path = Path(source.path)
            
            if path.is_file():
                # Single file upload
                doc_type = self.detect_document_type(path)
                content = await self.extract_text_from_document(path, doc_type)
                
                doc_id = await self.rag_service.add_document(
                    content=content,
                    document_type=DocumentType.TEXT,  # Convert to TEXT for RAG service
                    metadata={
                        **(source.metadata or {}),
                        "original_type": doc_type.value,
                        "filename": path.name,
                        "file_size": path.stat().st_size
                    },
                    source_path=str(path)
                )
                documents_added += 1
                document_ids.append(doc_id)
                
                if doc_id in self.rag_service.document_index:
                    chunks_created += self.rag_service.document_index[doc_id]["chunk_count"]
                    
            elif path.is_dir():
                # Multiple files in directory
                for file_path in path.rglob("*"):
                    if file_path.is_file():
                        try:
                            doc_type = self.detect_document_type(file_path)
                            content = await self.extract_text_from_document(file_path, doc_type)
                            
                            doc_id = await self.rag_service.add_document(
                                content=content,
                                document_type=DocumentType.TEXT,
                                metadata={
                                    **(source.metadata or {}),
                                    "original_type": doc_type.value,
                                    "filename": file_path.name,
                                    "relative_path": str(file_path.relative_to(path)),
                                    "file_size": file_path.stat().st_size
                                },
                                source_path=str(file_path)
                            )
                            documents_added += 1
                            document_ids.append(doc_id)
                            
                            if doc_id in self.rag_service.document_index:
                                chunks_created += self.rag_service.document_index[doc_id]["chunk_count"]
                                
                        except Exception as e:
                            logger.warning(f"Failed to process file {file_path}: {e}")
            
            processing_time = (time.time() - start_time) * 1000
            
            return DocumentLoadResult(
                source_name=source.name,
                source_type="upload",
                documents_added=documents_added,
                chunks_created=chunks_created,
                processing_time_ms=processing_time,
                success=True,
                document_ids=document_ids
            )
            
        except Exception as e:
            return DocumentLoadResult(
                source_name=source.name,
                source_type="upload",
                documents_added=0,
                chunks_created=0,
                processing_time_ms=(time.time() - start_time) * 1000,
                success=False,
                error_message=str(e)
            )
    
    async def _load_from_local_storage_enhanced(self, source: DocumentSource) -> DocumentLoadResult:
        """Load documents from local storage with enhanced type support"""
        start_time = time.time()
        documents_added = 0
        chunks_created = 0
        document_ids = []
        
        try:
            storage_path = Path(source.path)
            if not storage_path.exists():
                return DocumentLoadResult(
                    source_name=source.name,
                    source_type="local",
                    documents_added=0,
                    chunks_created=0,
                    processing_time_ms=(time.time() - start_time) * 1000,
                    success=False,
                    error_message=f"Path does not exist: {source.path}"
                )
            
            for file_path in storage_path.rglob("*"):
                if file_path.is_file():
                    try:
                        doc_type = self.detect_document_type(file_path)
                        content = await self.extract_text_from_document(file_path, doc_type)
                        
                        doc_id = await self.rag_service.add_document(
                            content=content,
                            document_type=DocumentType.TEXT,
                            metadata={
                                **(source.metadata or {}),
                                "original_type": doc_type.value,
                                "filename": file_path.name,
                                "storage_path": str(file_path.relative_to(storage_path)),
                                "source": "local_storage",
                                "file_size": file_path.stat().st_size
                            },
                            source_path=str(file_path)
                        )
                        documents_added += 1
                        document_ids.append(doc_id)
                        
                        if doc_id in self.rag_service.document_index:
                            chunks_created += self.rag_service.document_index[doc_id]["chunk_count"]
                            
                    except Exception as e:
                        logger.warning(f"Failed to process local file {file_path}: {e}")
            
            processing_time = (time.time() - start_time) * 1000
            
            return DocumentLoadResult(
                source_name=source.name,
                source_type="local",
                documents_added=documents_added,
                chunks_created=chunks_created,
                processing_time_ms=processing_time,
                success=True,
                document_ids=document_ids
            )
            
        except Exception as e:
            return DocumentLoadResult(
                source_name=source.name,
                source_type="local",
                documents_added=0,
                chunks_created=0,
                processing_time_ms=(time.time() - start_time) * 1000,
                success=False,
                error_message=str(e)
            )
    
    async def _load_from_cloud_storage(self, source: DocumentSource) -> DocumentLoadResult:
        """Load documents from cloud storage (simulated)"""
        start_time = time.time()
        documents_added = 0
        chunks_created = 0
        document_ids = []
        
        try:
            # Simulate cloud storage documents
            cloud_documents = [
                {
                    "title": "Cloud Storage Best Practices",
                    "content": "Cloud storage provides scalable, reliable, and cost-effective data storage solutions.",
                    "metadata": {"domain": "cloud", "category": "storage", "source": "cloud_storage"}
                }
            ]
            
            for doc in cloud_documents:
                doc_id = await self.rag_service.add_document(
                    content=doc["content"],
                    document_type=DocumentType.TEXT,
                    metadata={
                        **(source.metadata or {}),
                        **doc["metadata"],
                        "cloud_path": source.path
                    },
                    source_path=f"cloud://{source.path}/{doc['title'].lower().replace(' ', '_')}"
                )
                documents_added += 1
                document_ids.append(doc_id)
                
                if doc_id in self.rag_service.document_index:
                    chunks_created += self.rag_service.document_index[doc_id]["chunk_count"]
            
            processing_time = (time.time() - start_time) * 1000
            
            return DocumentLoadResult(
                source_name=source.name,
                source_type="cloud",
                documents_added=documents_added,
                chunks_created=chunks_created,
                processing_time_ms=processing_time,
                success=True,
                document_ids=document_ids
            )
            
        except Exception as e:
            return DocumentLoadResult(
                source_name=source.name,
                source_type="cloud",
                documents_added=0,
                chunks_created=0,
                processing_time_ms=(time.time() - start_time) * 1000,
                success=False,
                error_message=str(e)
            )
    
    async def _load_from_web_search(self, source: DocumentSource) -> DocumentLoadResult:
        """Load documents from web search results"""
        start_time = time.time()
        documents_added = 0
        chunks_created = 0
        document_ids = []
        
        try:
            # Simulate web search results
            web_documents = [
                {
                    "title": "Latest AI Developments 2024",
                    "content": "Recent developments in artificial intelligence include large language models and multimodal AI systems.",
                    "metadata": {"domain": "web", "category": "AI", "source": "web_search", "date": "2024"}
                }
            ]
            
            for doc in web_documents:
                doc_id = await self.rag_service.add_document(
                    content=doc["content"],
                    document_type=DocumentType.TEXT,
                    metadata={
                        **(source.metadata or {}),
                        **doc["metadata"],
                        "search_query": source.path
                    },
                    source_path=f"web://search/{source.path}/{doc['title'].lower().replace(' ', '_')}"
                )
                documents_added += 1
                document_ids.append(doc_id)
                
                if doc_id in self.rag_service.document_index:
                    chunks_created += self.rag_service.document_index[doc_id]["chunk_count"]
            
            processing_time = (time.time() - start_time) * 1000
            
            return DocumentLoadResult(
                source_name=source.name,
                source_type="web",
                documents_added=documents_added,
                chunks_created=chunks_created,
                processing_time_ms=processing_time,
                success=True,
                document_ids=document_ids
            )
            
        except Exception as e:
            return DocumentLoadResult(
                source_name=source.name,
                source_type="web",
                documents_added=0,
                chunks_created=0,
                processing_time_ms=(time.time() - start_time) * 1000,
                success=False,
                error_message=str(e)
            )
    
    async def _load_from_ai_provider(self, source: DocumentSource) -> DocumentLoadResult:
        """Load documents from AI provider queries"""
        start_time = time.time()
        documents_added = 0
        chunks_created = 0
        document_ids = []
        ai_responses = []
        
        try:
            # Create AI provider query
            ai_query = AIProviderQuery(
                provider=source.ai_provider or "openai",
                query=source.path,  # Use path as query
                model=None,  # Use default model
                max_tokens=1000,
                temperature=0.7
            )
            
            # Query AI provider
            ai_response = await self.query_ai_provider(ai_query)
            ai_responses.append(ai_response)
            
            if "error" not in ai_response:
                # Add AI response as document
                doc_id = await self.rag_service.add_document(
                    content=ai_response["content"],
                    document_type=DocumentType.TEXT,
                    metadata={
                        **(source.metadata or {}),
                        "ai_provider": ai_response["provider"],
                        "ai_model": ai_response.get("model"),
                        "query": source.path,
                        "tokens_used": ai_response.get("tokens_used"),
                        "source": "ai_provider"
                    },
                    source_path=f"ai://{ai_response['provider']}/{source.path}"
                )
                documents_added += 1
                document_ids.append(doc_id)
                
                if doc_id in self.rag_service.document_index:
                    chunks_created += self.rag_service.document_index[doc_id]["chunk_count"]
            
            processing_time = (time.time() - start_time) * 1000
            
            return DocumentLoadResult(
                source_name=source.name,
                source_type="ai_provider",
                documents_added=documents_added,
                chunks_created=chunks_created,
                processing_time_ms=processing_time,
                success=True,
                document_ids=document_ids,
                ai_provider_responses=ai_responses
            )
            
        except Exception as e:
            return DocumentLoadResult(
                source_name=source.name,
                source_type="ai_provider",
                documents_added=0,
                chunks_created=0,
                processing_time_ms=(time.time() - start_time) * 1000,
                success=False,
                error_message=str(e)
            )
    
    def print_summary(self):
        """Print summary of document loading results"""
        print("\n" + "="*80)
        print("ENHANCED DOCUMENT LOADING SUMMARY")
        print("="*80)
        
        total_documents = sum(r.documents_added for r in self.results)
        total_chunks = sum(r.chunks_created for r in self.results)
        total_time = sum(r.processing_time_ms for r in self.results)
        
        print(f"Total Documents Added: {total_documents}")
        print(f"Total Chunks Created: {total_chunks}")
        print(f"Total Processing Time: {total_time:.2f}ms")
        print(f"Average Time per Document: {total_time/total_documents:.2f}ms" if total_documents > 0 else "No documents processed")
        
        print("\nResults by Source:")
        print("-" * 50)
        
        for result in self.results:
            status = "✅ SUCCESS" if result.success else "❌ FAILED"
            print(f"{status} | {result.source_name} ({result.source_type})")
            print(f"    Documents: {result.documents_added}, Chunks: {result.chunks_created}")
            print(f"    Time: {result.processing_time_ms:.2f}ms")
            if result.error_message:
                print(f"    Error: {result.error_message}")
            if result.ai_provider_responses:
                print(f"    AI Responses: {len(result.ai_provider_responses)}")
            print()

async def main():
    """Main function to run the enhanced document loading script"""
    print("🚀 Enhanced RAG Document Loading Script")
    print("=" * 50)
    
    # Initialize RAG service
    print("📚 Initializing RAG Service...")
    rag_service = AdvancedRAGService()
    success = await rag_service.initialize()
    
    if not success:
        print("❌ Failed to initialize RAG service")
        return
    
    print("✅ RAG Service initialized successfully")
    
    # Create enhanced document loader
    loader = EnhancedDocumentLoader(rag_service)
    
    # Define document sources with AI provider integration
    sources = [
        # Upload sources
        DocumentSource(
            name="Sample Upload Files",
            source_type="upload",
            path="./sample_documents",
            metadata={"category": "sample", "priority": "high"}
        ),
        
        # Local storage sources
        DocumentSource(
            name="Local Documents",
            source_type="local",
            path="./documents",
            metadata={"category": "local", "priority": "medium"}
        ),
        
        # Cloud storage sources
        DocumentSource(
            name="Cloud Storage",
            source_type="cloud",
            path="s3://my-bucket/documents",
            metadata={"category": "cloud", "priority": "medium"}
        ),
        
        # Web search sources
        DocumentSource(
            name="Web Search Results",
            source_type="web",
            path="medical AI developments",
            metadata={"category": "web", "priority": "low"}
        ),
        
        # AI Provider sources
        DocumentSource(
            name="OpenAI Query",
            source_type="ai_provider",
            path="What are the latest developments in medical AI technology?",
            metadata={"category": "ai_query", "priority": "high"},
            ai_provider="openai"
        ),
        
        DocumentSource(
            name="Anthropic Query",
            source_type="ai_provider",
            path="Explain the benefits of RAG systems in healthcare applications",
            metadata={"category": "ai_query", "priority": "medium"},
            ai_provider="anthropic"
        )
    ]
    
    # Load documents concurrently
    print("\n📥 Loading documents from all sources concurrently...")
    results = await loader.load_all_documents_concurrent(sources)
    
    # Print summary
    loader.print_summary()
    
    # Test the RAG system
    print("\n🔍 Testing Enhanced RAG System...")
    
    # Create test queries
    test_queries = [
        "What are the latest developments in medical AI?",
        "How do RAG systems work?",
        "What are the benefits of cloud storage?",
        "Explain AI provider integration"
    ]
    
    for i, query_text in enumerate(test_queries, 1):
        print(f"\n--- Query {i}: {query_text} ---")
        
        try:
            query = AdvancedRAGQuery(
                query=query_text,
                max_results=5,
                similarity_threshold=0.5
            )
            
            response = await rag_service.query(query)
            
            print(f"✅ Retrieved {len(response.retrieved_chunks)} chunks")
            print(f"🎯 Confidence: {response.confidence_score:.2f}")
            print(f"⏱️  Time: {response.processing_time_ms:.2f}ms")
            print(f"📝 Response: {response.response[:150]}...")
            
        except Exception as e:
            print(f"❌ Query failed: {e}")
    
    # Save state
    print("\n💾 Saving RAG service state...")
    await rag_service.save_state()
    print("✅ State saved successfully")
    
    # Print final health status
    health = await rag_service.get_health_status()
    print(f"\n🏥 Final Health Status:")
    print(f"   Total Documents: {health['total_documents']}")
    print(f"   Total Chunks: {health['total_chunks']}")
    print(f"   Queries Processed: {health['queries_processed']}")
    print(f"   Cache Hit Rate: {health['cache_hit_rate']:.2%}")
    
    print("\n🎉 Enhanced document loading completed successfully!")

if __name__ == "__main__":
    # Run the script
    asyncio.run(main()) 