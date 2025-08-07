"""
LangChain Integration Service - Advanced AI Capabilities
Enhances all problem statement features with LangChain chains, agents, memory, and tools
"""

import asyncio
import json
import time
from typing import Dict, List, Any, Optional, Tuple, Union
from datetime import datetime
from dataclasses import dataclass
from enum import Enum
import structlog

# LangChain imports
try:
    from langchain.chains import LLMChain, ConversationChain, RetrievalQA, ConversationalRetrievalChain
    from langchain.agents import initialize_agent, AgentType, Tool
    from langchain.memory import ConversationBufferMemory, ConversationSummaryMemory
    from langchain.prompts import PromptTemplate
    from langchain.schema import Document, HumanMessage, AIMessage
    from langchain_community.vectorstores import Chroma, FAISS
    from langchain_community.embeddings import OpenAIEmbeddings, HuggingFaceEmbeddings
    from langchain.text_splitter import RecursiveCharacterTextSplitter
    from langchain_community.document_loaders import PyPDFLoader, TextLoader, Docx2txtLoader
    from langchain_community.chat_models import ChatOpenAI, ChatAnthropic
    from langchain_community.llms import OpenAI, Anthropic
    from langchain.tools import BaseTool, tool
    from langchain.callbacks import StreamingStdOutCallbackHandler
    from langchain_community.utilities import WikipediaAPIWrapper, SerpAPIWrapper
    from langchain.chains.question_answering import load_qa_chain
    from langchain.chains.summarize import load_summarize_chain
    from langchain.chains.llm import LLMChain
    from langchain.output_parsers import PydanticOutputParser
    try:
        from langchain.pydantic_v1 import BaseModel, Field
    except ImportError:
        from pydantic import BaseModel, Field
    LANGCHAIN_AVAILABLE = True
except ImportError as e:
    print(f"Warning: LangChain not available: {e}")
    LANGCHAIN_AVAILABLE = False

# Medical AI imports
try:
    import spacy
    from spacy import displacy
    MEDICAL_NLP_AVAILABLE = True
except ImportError:
    MEDICAL_NLP_AVAILABLE = False

from app.core.config import settings
from app.services.medical_rag_service import MedicalDocumentType

logger = structlog.get_logger()

class ChainType(Enum):
    """Types of LangChain chains"""
    CONVERSATION = "conversation"
    RETRIEVAL_QA = "retrieval_qa"
    SUMMARIZATION = "summarization"
    TRANSLATION = "translation"
    SENTIMENT_ANALYSIS = "sentiment_analysis"
    MEDICAL_ANALYSIS = "medical_analysis"
    DOCUMENT_PROCESSING = "document_processing"
    SPEAKER_ANALYSIS = "speaker_analysis"

class AgentType(Enum):
    """Types of LangChain agents"""
    ZERO_SHOT = "zero_shot"
    CONVERSATIONAL = "conversational"
    REACT = "react"
    MEDICAL_EXPERT = "medical_expert"
    DOCUMENT_PROCESSOR = "document_processor"
    SPEAKER_ANALYZER = "speaker_analyzer"

@dataclass
class LangChainConfig:
    """Configuration for LangChain integration"""
    enable_chains: bool = True
    enable_agents: bool = True
    enable_memory: bool = True
    enable_tools: bool = True
    enable_streaming: bool = True
    max_memory_size: int = 1000
    chain_timeout: int = 30
    agent_timeout: int = 60

# Only define these classes if LangChain is available
if LANGCHAIN_AVAILABLE:
    class MedicalAnalysisOutput(BaseModel):
        """Output schema for medical analysis"""
        symptoms: List[str] = Field(description="List of identified symptoms")
        possible_conditions: List[str] = Field(description="Possible medical conditions")
        severity: str = Field(description="Severity level (mild/moderate/severe/critical)")
        urgency: str = Field(description="Urgency level (routine/soon/urgent/emergency)")
        recommendations: List[str] = Field(description="Recommended actions")
        confidence: float = Field(description="Confidence score (0-1)")

    class DocumentAnalysisOutput(BaseModel):
        """Output schema for document analysis"""
        languages: List[str] = Field(description="Detected languages")
        content_summary: str = Field(description="Document summary")
        key_topics: List[str] = Field(description="Key topics identified")
        sentiment: str = Field(description="Overall sentiment")
        confidence: float = Field(description="Analysis confidence")

    class SpeakerAnalysisOutput(BaseModel):
        """Output schema for speaker analysis"""
        speakers: List[str] = Field(description="Identified speakers")
        languages: List[str] = Field(description="Detected languages")
        transcription: str = Field(description="Full transcription")
        sentiment_analysis: Dict[str, str] = Field(description="Speaker-wise sentiment")
        confidence: float = Field(description="Analysis confidence")
else:
    # Fallback classes when LangChain is not available
    class MedicalAnalysisOutput:
        """Fallback output schema for medical analysis"""
        def __init__(self, symptoms=None, possible_conditions=None, severity=None, urgency=None, recommendations=None, confidence=None):
            self.symptoms = symptoms or []
            self.possible_conditions = possible_conditions or []
            self.severity = severity or "unknown"
            self.urgency = urgency or "unknown"
            self.recommendations = recommendations or []
            self.confidence = confidence or 0.0

    class DocumentAnalysisOutput:
        """Fallback output schema for document analysis"""
        def __init__(self, languages=None, content_summary=None, key_topics=None, sentiment=None, confidence=None):
            self.languages = languages or []
            self.content_summary = content_summary or ""
            self.key_topics = key_topics or []
            self.sentiment = sentiment or "neutral"
            self.confidence = confidence or 0.0

    class SpeakerAnalysisOutput:
        """Fallback output schema for speaker analysis"""
        def __init__(self, speakers=None, languages=None, transcription=None, sentiment_analysis=None, confidence=None):
            self.speakers = speakers or []
            self.languages = languages or []
            self.transcription = transcription or ""
            self.sentiment_analysis = sentiment_analysis or {}
            self.confidence = confidence or 0.0

class LangChainIntegrationService:
    """Comprehensive LangChain integration service"""
    
    def __init__(self):
        self.config = LangChainConfig()
        self.initialized = False
        
        # Core components
        self.llm_models = {}
        self.chains = {}
        self.agents = {}
        self.memory_systems = {}
        self.tools = {}
        self.vector_stores = {}
        
        # Medical-specific components
        self.medical_chains = {}
        self.document_chains = {}
        self.speaker_chains = {}
        
        # Performance tracking
        self.performance_metrics = {}
        self.chain_usage_stats = {}
        
    async def initialize(self):
        """Initialize LangChain integration"""
        if not LANGCHAIN_AVAILABLE:
            logger.warning("LangChain not available - using fallback services")
            return
            
        try:
            logger.info("Initializing LangChain Integration Service")
            
            # Initialize LLM models
            await self._initialize_llm_models()
            
            # Initialize chains
            await self._initialize_chains()
            
            # Initialize agents
            await self._initialize_agents()
            
            # Initialize memory systems
            await self._initialize_memory()
            
            # Initialize tools
            await self._initialize_tools()
            
            # Initialize vector stores
            await self._initialize_vector_stores()
            
            self.initialized = True
            logger.info("LangChain Integration Service initialized successfully")
            
        except Exception as e:
            logger.error("Failed to initialize LangChain Integration Service", error=str(e))
            raise
    
    async def _initialize_llm_models(self):
        """Initialize LLM models"""
        try:
            # OpenAI models
            if settings.OPENAI_API_KEY:
                self.llm_models['openai_gpt4'] = ChatOpenAI(
                    model_name="gpt-4",
                    temperature=0.1,
                    streaming=self.config.enable_streaming
                )
                self.llm_models['openai_gpt35'] = ChatOpenAI(
                    model_name="gpt-3.5-turbo",
                    temperature=0.1
                )
            
            # Anthropic models
            if settings.ANTHROPIC_API_KEY:
                self.llm_models['anthropic_claude'] = ChatAnthropic(
                    model="claude-3-sonnet-20240229",
                    temperature=0.1
                )
            
            logger.info(f"Initialized {len(self.llm_models)} LLM models")
            
        except Exception as e:
            logger.error("LLM model initialization failed", error=str(e))
    
    async def _initialize_chains(self):
        """Initialize LangChain chains with real RAG integration"""
        try:
            # Initialize medical RAG service for retriever
            from app.services.medical_rag_service import MedicalRAGService
            self.medical_rag_service = MedicalRAGService()
            await self.medical_rag_service.initialize()
            
            # Medical analysis chain with RetrievalQA
            medical_prompt = PromptTemplate(
                input_variables=["context", "question"],
                template="""
                You are a medical expert AI assistant. Use the following medical knowledge to answer the question.
                
                Medical Knowledge Context:
                {context}
                
                Question: {question}
                
                Provide a comprehensive medical analysis in the following JSON format:
                {{
                    "symptoms": ["symptom1", "symptom2"],
                    "possible_conditions": ["condition1", "condition2"],
                    "severity": "mild/moderate/severe/critical",
                    "urgency": "routine/soon/urgent/emergency",
                    "recommendations": ["recommendation1", "recommendation2"],
                    "confidence": 0.85,
                    "sources_used": ["source1", "source2"]
                }}
                
                Important: Always base your analysis on the provided medical context. If the context doesn't contain relevant information, clearly state that you need more information.
                """
            )
            
            if 'openai_gpt4' in self.llm_models:
                # Get medical retriever
                medical_retriever = self.medical_rag_service.get_retriever(
                    collection_name="medical_clinical_guideline",
                    k=5,
                    similarity_threshold=0.7
                )
                
                # Create RetrievalQA chain
                self.medical_chains['symptom_analysis'] = RetrievalQA.from_chain_type(
                    llm=self.llm_models['openai_gpt4'],
                    chain_type="stuff",
                    retriever=medical_retriever,
                    chain_type_kwargs={"prompt": medical_prompt},
                    return_source_documents=True
                )
                
                # Create ConversationalRetrievalChain for chat-like interactions
                self.medical_chains['conversational_medical'] = ConversationalRetrievalChain.from_llm(
                    llm=self.llm_models['openai_gpt4'],
                    retriever=medical_retriever,
                    memory=self.memory_systems.get('medical'),
                    return_source_documents=True
                )
                
                # Attach memory to RetrievalQA chain
                if 'medical' in self.memory_systems:
                    self.medical_chains['symptom_analysis'].memory = self.memory_systems['medical']
            
            # Document processing chain with RetrievalQA
            document_prompt = PromptTemplate(
                input_variables=["context", "question"],
                template="""
                You are a document analysis expert. Analyze the following document content and answer the question.
                
                Document Content:
                {context}
                
                Question: {question}
                
                Provide analysis in the following JSON format:
                {{
                    "languages": ["lang1", "lang2"],
                    "content_summary": "summary",
                    "key_topics": ["topic1", "topic2"],
                    "sentiment": "positive/negative/neutral",
                    "confidence": 0.85,
                    "document_type": "type",
                    "sources_used": ["source1", "source2"]
                }}
                """
            )
            
            if 'anthropic_claude' in self.llm_models:
                # Get document retriever
                document_retriever = self.medical_rag_service.get_retriever(
                    collection_name="medical_disease_encyclopedia",
                    k=5,
                    similarity_threshold=0.7
                )
                
                # Create RetrievalQA chain for document analysis
                self.document_chains['content_analysis'] = RetrievalQA.from_chain_type(
                    llm=self.llm_models['anthropic_claude'],
                    chain_type="stuff",
                    retriever=document_retriever,
                    chain_type_kwargs={"prompt": document_prompt},
                    return_source_documents=True
                )
                
                # Create summarization chain
                self.document_chains['document_summarization'] = load_summarize_chain(
                    llm=self.llm_models['anthropic_claude'],
                    chain_type="map_reduce",
                    verbose=True
                )
                
                # Attach memory to document analysis chain
                if 'document' in self.memory_systems:
                    self.document_chains['content_analysis'].memory = self.memory_systems['document']
            
            # Speaker analysis chain with enhanced processing
            speaker_prompt = PromptTemplate(
                input_variables=["context", "question"],
                template="""
                You are an audio analysis expert. Analyze the following audio transcription and answer the question.
                
                Audio Content:
                {context}
                
                Question: {question}
                
                Provide analysis in the following JSON format:
                {{
                    "speakers": ["speaker1", "speaker2"],
                    "languages": ["lang1", "lang2"],
                    "transcription": "full_transcription",
                    "sentiment_analysis": {{"speaker1": "positive", "speaker2": "neutral"}},
                    "confidence": 0.85,
                    "medical_context": "medical_relevance",
                    "sources_used": ["source1", "source2"]
                }}
                """
            )
            
            if 'openai_gpt4' in self.llm_models:
                # Get general retriever for audio context
                audio_retriever = self.medical_rag_service.get_retriever(
                    k=3,
                    similarity_threshold=0.6
                )
                
                # Create RetrievalQA chain for speaker analysis
                self.speaker_chains['audio_analysis'] = RetrievalQA.from_chain_type(
                    llm=self.llm_models['openai_gpt4'],
                    chain_type="stuff",
                    retriever=audio_retriever,
                    chain_type_kwargs={"prompt": speaker_prompt},
                    return_source_documents=True
                )
                
                # Create conversation chain for speaker interactions
                self.speaker_chains['speaker_conversation'] = ConversationalRetrievalChain.from_llm(
                    llm=self.llm_models['openai_gpt4'],
                    retriever=audio_retriever,
                    memory=self.memory_systems.get('conversation'),
                    return_source_documents=True
                )
                
                # Attach memory to speaker analysis chain
                if 'conversation' in self.memory_systems:
                    self.speaker_chains['audio_analysis'].memory = self.memory_systems['conversation']
            
            logger.info(f"Initialized {len(self.medical_chains) + len(self.document_chains) + len(self.speaker_chains)} chains with RAG integration")
            
        except Exception as e:
            logger.error("Chain initialization failed", error=str(e))
            # Fallback to simple chains if RAG integration fails
            await self._initialize_fallback_chains()
    
    async def _initialize_agents(self):
        """Initialize LangChain agents"""
        try:
            # Medical expert agent
            if 'openai_gpt4' in self.llm_models:
                medical_tools = [
                    Tool(
                        name="symptom_analyzer",
                        func=self._analyze_symptoms_tool,
                        description="Analyze medical symptoms and provide diagnosis"
                    ),
                    Tool(
                        name="drug_interaction_checker",
                        func=self._check_drug_interactions_tool,
                        description="Check for drug interactions"
                    )
                ]
                
                self.agents['medical_expert'] = initialize_agent(
                    tools=medical_tools,
                    llm=self.llm_models['openai_gpt4'],
                    agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
                    verbose=True
                )
            
            # Document processing agent
            if 'anthropic_claude' in self.llm_models:
                document_tools = [
                    Tool(
                        name="document_analyzer",
                        func=self._analyze_document_tool,
                        description="Analyze document content and structure"
                    ),
                    Tool(
                        name="language_detector",
                        func=self._detect_languages_tool,
                        description="Detect languages in document"
                    )
                ]
                
                self.agents['document_processor'] = initialize_agent(
                    tools=document_tools,
                    llm=self.llm_models['anthropic_claude'],
                    agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
                    verbose=True
                )
            
            logger.info(f"Initialized {len(self.agents)} agents")
            
        except Exception as e:
            logger.error("Agent initialization failed", error=str(e))
    
    async def _initialize_memory(self):
        """Initialize memory systems"""
        try:
            # Conversation memory
            self.memory_systems['conversation'] = ConversationBufferMemory(
                memory_key="chat_history",
                return_messages=True
            )
            
            # Medical analysis memory
            medical_llm = self.llm_models.get('openai_gpt35') or self.llm_models.get('openai_gpt4') or list(self.llm_models.values())[0] if self.llm_models else None
            if medical_llm:
                self.memory_systems['medical'] = ConversationSummaryMemory(
                    llm=medical_llm,
                    memory_key="medical_history",
                    return_messages=True
                )
            else:
                self.memory_systems['medical'] = ConversationBufferMemory(
                    memory_key="medical_history",
                    return_messages=True
                )
            
            # Document processing memory
            self.memory_systems['document'] = ConversationBufferMemory(
                memory_key="document_history",
                return_messages=True
            )
            
            logger.info(f"Initialized {len(self.memory_systems)} memory systems")
            
        except Exception as e:
            logger.error("Memory initialization failed", error=str(e))
    
    async def _initialize_tools(self):
        """Initialize custom tools as LangChain Tool objects"""
        try:
            # Medical tools
            self.tools['symptom_analyzer'] = Tool(
                name="symptom_analyzer",
                description="Analyze medical symptoms and provide assessment",
                func=self._analyze_symptoms_tool
            )
            
            self.tools['drug_interaction_checker'] = Tool(
                name="drug_interaction_checker",
                description="Check for drug interactions and side effects",
                func=self._check_drug_interactions_tool
            )
            
            self.tools['medical_knowledge_search'] = Tool(
                name="medical_knowledge_search",
                description="Search medical knowledge base for information",
                func=self._search_medical_knowledge_tool
            )
            
            # Document tools
            self.tools['document_analyzer'] = Tool(
                name="document_analyzer",
                description="Analyze document content and extract key information",
                func=self._analyze_document_tool
            )
            
            self.tools['language_detector'] = Tool(
                name="language_detector",
                description="Detect languages present in text",
                func=self._detect_languages_tool
            )
            
            self.tools['content_summarizer'] = Tool(
                name="content_summarizer",
                description="Summarize long text content",
                func=self._summarize_content_tool
            )
            
            # Speaker tools
            self.tools['speaker_analyzer'] = Tool(
                name="speaker_analyzer",
                description="Analyze speakers in audio and extract information",
                func=self._analyze_speakers_tool
            )
            
            self.tools['transcription_processor'] = Tool(
                name="transcription_processor",
                description="Process audio transcription and extract insights",
                func=self._process_transcription_tool
            )
            
            self.tools['sentiment_analyzer'] = Tool(
                name="sentiment_analyzer",
                description="Analyze sentiment of text content",
                func=self._analyze_sentiment_tool
            )
            
            logger.info(f"Initialized {len(self.tools)} LangChain tools")
            
        except Exception as e:
            logger.error("Tool initialization failed", error=str(e))
    
    async def _initialize_fallback_chains(self):
        """Initialize fallback chains when RAG integration fails"""
        try:
            logger.warning("Initializing fallback chains without RAG integration")
            
            # Simple medical analysis chain
            medical_prompt = PromptTemplate(
                input_variables=["symptoms", "context"],
                template="""
                Analyze the following medical symptoms and provide a comprehensive assessment:
                
                Symptoms: {symptoms}
                Context: {context}
                
                Provide analysis in the following JSON format:
                {{
                    "symptoms": ["symptom1", "symptom2"],
                    "possible_conditions": ["condition1", "condition2"],
                    "severity": "mild/moderate/severe/critical",
                    "urgency": "routine/soon/urgent/emergency",
                    "recommendations": ["recommendation1", "recommendation2"],
                    "confidence": 0.85
                }}
                """
            )
            
            if 'openai_gpt4' in self.llm_models:
                self.medical_chains['symptom_analysis'] = LLMChain(
                    llm=self.llm_models['openai_gpt4'],
                    prompt=medical_prompt
                )
            
            # Simple document processing chain
            document_prompt = PromptTemplate(
                input_variables=["content", "languages"],
                template="""
                Analyze the following document content:
                
                Content: {content}
                Languages: {languages}
                
                Provide analysis in the following JSON format:
                {{
                    "languages": ["lang1", "lang2"],
                    "content_summary": "summary",
                    "key_topics": ["topic1", "topic2"],
                    "sentiment": "positive/negative/neutral",
                    "confidence": 0.85
                }}
                """
            )
            
            if 'anthropic_claude' in self.llm_models:
                self.document_chains['content_analysis'] = LLMChain(
                    llm=self.llm_models['anthropic_claude'],
                    prompt=document_prompt
                )
            
            # Simple speaker analysis chain
            speaker_prompt = PromptTemplate(
                input_variables=["transcription", "audio_context"],
                template="""
                Analyze the following audio transcription:
                
                Transcription: {transcription}
                Audio Context: {audio_context}
                
                Provide analysis in the following JSON format:
                {{
                    "speakers": ["speaker1", "speaker2"],
                    "languages": ["lang1", "lang2"],
                    "transcription": "full_transcription",
                    "sentiment_analysis": {{"speaker1": "positive", "speaker2": "neutral"}},
                    "confidence": 0.85
                }}
                """
            )
            
            if 'openai_gpt4' in self.llm_models:
                self.speaker_chains['audio_analysis'] = LLMChain(
                    llm=self.llm_models['openai_gpt4'],
                    prompt=speaker_prompt
                )
            
            logger.info("Fallback chains initialized successfully")
            
        except Exception as e:
            logger.error("Fallback chain initialization failed", error=str(e))
    
    async def _initialize_vector_stores(self):
        """Initialize vector stores"""
        try:
            # Initialize embeddings
            if settings.OPENAI_API_KEY:
                embeddings = OpenAIEmbeddings()
            else:
                embeddings = HuggingFaceEmbeddings()
            
            # Medical knowledge vector store
            self.vector_stores['medical'] = Chroma(
                collection_name="medical_knowledge",
                embedding_function=embeddings
            )
            
            # Document vector store
            self.vector_stores['documents'] = Chroma(
                collection_name="processed_documents",
                embedding_function=embeddings
            )
            
            logger.info(f"Initialized {len(self.vector_stores)} vector stores")
            
        except Exception as e:
            logger.error("Vector store initialization failed", error=str(e))
    
    # Tool implementations with real logic
    async def _analyze_symptoms_tool(self, symptoms: str) -> str:
        """Analyze medical symptoms using LangChain medical chain"""
        try:
            if hasattr(self, 'medical_rag_service') and self.medical_rag_service:
                # Use the medical RAG service directly
                from app.services.medical_rag_service import RAGQuery
                rag_query = RAGQuery(
                    query=f"Analyze these symptoms: {symptoms}",
                    max_results=3,
                    similarity_threshold=0.7
                )
                response = await self.medical_rag_service.query_medical_knowledge(rag_query)
                return response.generated_response
            else:
                # Fallback to LangChain chain
                result = await self.analyze_symptoms_with_langchain(symptoms)
                return result.get("analysis", f"Analysis of symptoms: {symptoms}")
        except Exception as e:
            logger.error(f"Error analyzing symptoms: {str(e)}")
            return f"Error analyzing symptoms: {str(e)}"
    
    async def _check_drug_interactions_tool(self, drugs: str) -> str:
        """Check for drug interactions using medical knowledge base"""
        try:
            if hasattr(self, 'medical_rag_service') and self.medical_rag_service:
                from app.services.medical_rag_service import RAGQuery
                rag_query = RAGQuery(
                    query=f"Check drug interactions for: {drugs}",
                    document_types=[MedicalDocumentType.DRUG_INFORMATION],
                    max_results=5,
                    similarity_threshold=0.7
                )
                response = await self.medical_rag_service.query_medical_knowledge(rag_query)
                return response.generated_response
            else:
                return f"Drug interaction check for: {drugs} - Medical knowledge base not available"
        except Exception as e:
            logger.error(f"Error checking drug interactions: {str(e)}")
            return f"Error checking drug interactions: {str(e)}"
    
    async def _analyze_document_tool(self, content: str) -> str:
        """Analyze document content using LangChain document chain"""
        try:
            result = await self.process_document_with_langchain(content, ["en"])
            return result.get("analysis", f"Document analysis for content: {content[:100]}...")
        except Exception as e:
            logger.error(f"Error analyzing document: {str(e)}")
            return f"Error analyzing document: {str(e)}"
    
    async def _detect_languages_tool(self, text: str) -> str:
        """Detect languages in text using language detection"""
        try:
            # Simple language detection based on common patterns
            languages = []
            
            # Check for Hindi/Devanagari script
            if any('\u0900' <= char <= '\u097F' for char in text):
                languages.append("Hindi")
            
            # Check for Tamil script
            if any('\u0B80' <= char <= '\u0BFF' for char in text):
                languages.append("Tamil")
            
            # Check for Telugu script
            if any('\u0C00' <= char <= '\u0C7F' for char in text):
                languages.append("Telugu")
            
            # Check for Bengali script
            if any('\u0980' <= char <= '\u09FF' for char in text):
                languages.append("Bengali")
            
            # Check for Russian/Cyrillic script
            if any('\u0400' <= char <= '\u04FF' for char in text):
                languages.append("Russian")
            
            # Check for Japanese (Hiragana and Katakana)
            if any('\u3040' <= char <= '\u309F' or '\u30A0' <= char <= '\u30FF' for char in text):
                languages.append("Japanese")
            
            # Check for Chinese (Simplified and Traditional)
            if any('\u4E00' <= char <= '\u9FFF' for char in text):
                languages.append("Chinese")
            
            # Check for Korean
            if any('\uAC00' <= char <= '\uD7AF' for char in text):
                languages.append("Korean")
            
            # Check for Arabic
            if any('\u0600' <= char <= '\u06FF' for char in text):
                languages.append("Arabic")
            
            # Check for Thai
            if any('\u0E00' <= char <= '\u0E7F' for char in text):
                languages.append("Thai")
            
            # Check for European languages using common words
            text_lower = text.lower()
            
            # Spanish common words
            spanish_words = ['el', 'la', 'de', 'que', 'y', 'a', 'en', 'un', 'es', 'se', 'no', 'te', 'lo', 'le', 'da', 'su', 'por', 'son', 'con', 'para', 'al', 'del', 'las', 'una', 'como', 'pero', 'sus', 'me', 'hasta', 'hay', 'donde', 'han', 'quien', 'están', 'estado', 'desde', 'todo', 'nos', 'durante', 'todos', 'uno', 'les', 'ni', 'contra', 'otros', 'ese', 'eso', 'ante', 'ellos', 'e', 'esto', 'mí', 'antes', 'algunos', 'qué', 'unos', 'yo', 'otro', 'otras', 'otra', 'él', 'tanto', 'esa', 'estos', 'mucho', 'quienes', 'nada', 'muchos', 'cual', 'poco', 'ella', 'estar', 'estas', 'algunas', 'algo', 'nosotros']
            if any(word in text_lower for word in spanish_words[:10]):
                languages.append("Spanish")
            
            # French common words
            french_words = ['le', 'la', 'de', 'et', 'à', 'un', 'est', 'il', 'que', 'ce', 'en', 'on', 'ça', 'une', 'au', 'qui', 'ne', 'les', 'se', 'des', 'du', 'pour', 'par', 'dans', 'est', 'sur', 'qui', 'ce', 'une', 'au', 'qui', 'ne', 'les', 'se', 'des', 'du', 'pour', 'par', 'dans', 'est', 'sur']
            if any(word in text_lower for word in french_words[:10]):
                languages.append("French")
            
            # German common words
            german_words = ['der', 'die', 'das', 'und', 'in', 'den', 'von', 'zu', 'mit', 'sich', 'auf', 'für', 'ist', 'im', 'dem', 'nicht', 'ein', 'eine', 'als', 'auch', 'es', 'an', 'werden', 'aus', 'er', 'hat', 'dass', 'sie', 'nach', 'wird', 'bei', 'einer', 'um', 'am', 'noch', 'wie', 'einem', 'über', 'einen', 'so', 'zum', 'zur', 'zurück', 'nur', 'vor', 'bis', 'mehr', 'durch', 'man', 'deren', 'dessen', 'ihrer']
            if any(word in text_lower for word in german_words[:10]):
                languages.append("German")
            
            # Italian common words
            italian_words = ['il', 'la', 'di', 'che', 'e', 'a', 'in', 'un', 'è', 'per', 'sono', 'con', 'si', 'una', 'da', 'come', 'ma', 'questo', 'lo', 'ha', 'o', 'dal', 'dalla', 'dal', 'dalla', 'dal', 'dalla', 'dal', 'dalla', 'dal', 'dalla']
            if any(word in text_lower for word in italian_words[:10]):
                languages.append("Italian")
            
            # Portuguese common words
            portuguese_words = ['o', 'a', 'de', 'e', 'que', 'do', 'da', 'em', 'um', 'para', 'é', 'com', 'não', 'uma', 'os', 'no', 'se', 'na', 'por', 'mais', 'as', 'dos', 'como', 'mas', 'foi', 'ele', 'das', 'tem', 'à', 'seu', 'sua', 'ou', 'ser', 'quando', 'muito', 'há', 'nos', 'já', 'está', 'eu', 'também', 'só', 'pelo', 'pela', 'até', 'isso', 'ela', 'entre', 'era', 'depois', 'sem', 'mesmo', 'aos', 'ter', 'seus', 'suas']
            if any(word in text_lower for word in portuguese_words[:10]):
                languages.append("Portuguese")
            
            # Default to English if no other languages detected
            if not languages:
                languages.append("English")
            
            return f"Detected languages: {', '.join(languages)}"
        except Exception as e:
            logger.error(f"Error detecting languages: {str(e)}")
            return f"Error detecting languages: {str(e)}"
    
    async def _analyze_speakers_tool(self, audio_data: str) -> str:
        """Analyze speakers in audio using LangChain speaker chain"""
        try:
            # This would integrate with actual speech-to-text service
            # For now, assume audio_data contains transcription
            result = await self.analyze_speakers_with_langchain(audio_data, "Audio analysis")
            return result.get("analysis", "Speaker analysis completed")
        except Exception as e:
            logger.error(f"Error analyzing speakers: {str(e)}")
            return f"Error analyzing speakers: {str(e)}"
    
    async def _process_transcription_tool(self, transcription: str) -> str:
        """Process audio transcription using LangChain"""
        try:
            # Use the speaker analysis chain to process transcription
            result = await self.analyze_speakers_with_langchain(transcription, "Transcription processing")
            return result.get("analysis", f"Processed transcription: {transcription[:100]}...")
        except Exception as e:
            logger.error(f"Error processing transcription: {str(e)}")
            return f"Error processing transcription: {str(e)}"
    
    async def _analyze_sentiment_tool(self, text: str) -> str:
        """Analyze sentiment of text using LangChain"""
        try:
            # Use document analysis chain for sentiment analysis
            result = await self.process_document_with_langchain(text, ["en"])
            sentiment = result.get("sentiment", "neutral")
            return f"Sentiment analysis: {sentiment.capitalize()}"
        except Exception as e:
            logger.error(f"Error analyzing sentiment: {str(e)}")
            return f"Error analyzing sentiment: {str(e)}"
    
    async def _search_medical_knowledge_tool(self, query: str) -> str:
        """Search medical knowledge base using RAG service"""
        try:
            if hasattr(self, 'medical_rag_service') and self.medical_rag_service:
                from app.services.medical_rag_service import RAGQuery
                rag_query = RAGQuery(
                    query=query,
                    max_results=3,
                    similarity_threshold=0.7
                )
                response = await self.medical_rag_service.query_medical_knowledge(rag_query)
                return response.generated_response
            else:
                return f"Medical knowledge search for: {query} - Medical knowledge base not available"
        except Exception as e:
            logger.error(f"Error searching medical knowledge: {str(e)}")
            return f"Error searching medical knowledge: {str(e)}"
    
    async def _summarize_content_tool(self, content: str) -> str:
        """Summarize content using LangChain summarization chain"""
        try:
            result = await self.summarize_document_with_langchain(content)
            return result.get("summary", f"Content summary: {content[:50]}...")
        except Exception as e:
            logger.error(f"Error summarizing content: {str(e)}")
            return f"Error summarizing content: {str(e)}"
    
    # Public API methods
    async def analyze_symptoms_with_langchain(self, symptoms: str, context: str = "") -> Dict[str, Any]:
        """Analyze symptoms using LangChain medical chain with RAG"""
        if not self.initialized:
            raise RuntimeError("LangChain Integration Service not initialized")
        
        try:
            if 'symptom_analysis' in self.medical_chains:
                # Use RetrievalQA chain
                result = await self.medical_chains['symptom_analysis'].arun(
                    query=f"Analyze these symptoms: {symptoms}. Context: {context}"
                )
                
                # Extract source documents if available
                source_docs = []
                if hasattr(result, 'source_documents'):
                    source_docs = [doc.metadata.get('title', 'Unknown') for doc in result.source_documents]
                
                # Parse JSON response
                try:
                    parsed_result = json.loads(result['result'])
                    parsed_result['sources_used'] = source_docs
                    return parsed_result
                except (json.JSONDecodeError, KeyError):
                    # If not JSON, return as text with sources
                    return {
                        "analysis": result['result'] if isinstance(result, dict) else str(result),
                        "sources_used": source_docs,
                        "confidence": 0.8
                    }
            else:
                return {"error": "Medical analysis chain not available"}
                
        except Exception as e:
            logger.error("LangChain symptom analysis failed", error=str(e))
            return {"error": str(e)}
    
    async def process_document_with_langchain(self, content: str, languages: List[str]) -> Dict[str, Any]:
        """Process document using LangChain document chain with RAG"""
        if not self.initialized:
            raise RuntimeError("LangChain Integration Service not initialized")
        
        try:
            if 'content_analysis' in self.document_chains:
                # Use RetrievalQA chain
                result = await self.document_chains['content_analysis'].arun(
                    query=f"Analyze this document content: {content[:500]}... Languages: {', '.join(languages)}"
                )
                
                # Extract source documents if available
                source_docs = []
                if hasattr(result, 'source_documents'):
                    source_docs = [doc.metadata.get('title', 'Unknown') for doc in result.source_documents]
                
                # Parse JSON response
                try:
                    parsed_result = json.loads(result['result'])
                    parsed_result['sources_used'] = source_docs
                    return parsed_result
                except (json.JSONDecodeError, KeyError):
                    # If not JSON, return as text with sources
                    return {
                        "analysis": result['result'] if isinstance(result, dict) else str(result),
                        "sources_used": source_docs,
                        "confidence": 0.8
                    }
            else:
                return {"error": "Document analysis chain not available"}
                
        except Exception as e:
            logger.error("LangChain document processing failed", error=str(e))
            return {"error": str(e)}
    
    async def analyze_speakers_with_langchain(self, transcription: str, audio_context: str = "") -> Dict[str, Any]:
        """Analyze speakers using LangChain speaker chain with RAG"""
        if not self.initialized:
            raise RuntimeError("LangChain Integration Service not initialized")
        
        try:
            if 'audio_analysis' in self.speaker_chains:
                # Use RetrievalQA chain
                result = await self.speaker_chains['audio_analysis'].arun(
                    query=f"Analyze this audio transcription: {transcription}. Context: {audio_context}"
                )
                
                # Extract source documents if available
                source_docs = []
                if hasattr(result, 'source_documents'):
                    source_docs = [doc.metadata.get('title', 'Unknown') for doc in result.source_documents]
                
                # Parse JSON response
                try:
                    parsed_result = json.loads(result['result'])
                    parsed_result['sources_used'] = source_docs
                    return parsed_result
                except (json.JSONDecodeError, KeyError):
                    # If not JSON, return as text with sources
                    return {
                        "analysis": result['result'] if isinstance(result, dict) else str(result),
                        "sources_used": source_docs,
                        "confidence": 0.8
                    }
            else:
                return {"error": "Speaker analysis chain not available"}
                
        except Exception as e:
            logger.error("LangChain speaker analysis failed", error=str(e))
            return {"error": str(e)}
    
    async def summarize_document_with_langchain(self, content: str) -> Dict[str, Any]:
        """Summarize document using LangChain summarization chain"""
        if not self.initialized:
            raise RuntimeError("LangChain Integration Service not initialized")
        
        try:
            if 'document_summarization' in self.document_chains:
                # Create documents for summarization
                from langchain.schema import Document
                docs = [Document(page_content=content)]
                
                result = await self.document_chains['document_summarization'].arun(docs)
                
                return {
                    "summary": result['output_text'] if isinstance(result, dict) else str(result),
                    "confidence": 0.85
                }
            else:
                return {"error": "Document summarization chain not available"}
                
        except Exception as e:
            logger.error("LangChain document summarization failed", error=str(e))
            return {"error": str(e)}
    
    async def conversational_medical_query(self, question: str, chat_history: List[str] = None) -> Dict[str, Any]:
        """Query medical knowledge using conversational chain with memory"""
        if not self.initialized:
            raise RuntimeError("LangChain Integration Service not initialized")
        
        try:
            if 'conversational_medical' in self.medical_chains:
                result = await self.medical_chains['conversational_medical'].arun(
                    question=question
                )
                
                # Extract source documents if available
                source_docs = []
                if hasattr(result, 'source_documents'):
                    source_docs = [doc.metadata.get('title', 'Unknown') for doc in result.source_documents]
                
                return {
                    "answer": result['answer'] if isinstance(result, dict) else str(result),
                    "sources_used": source_docs,
                    "confidence": 0.85
                }
            else:
                return {"error": "Conversational medical chain not available"}
                
        except Exception as e:
            logger.error("LangChain conversational medical query failed", error=str(e))
            return {"error": str(e)}
    
    async def run_medical_agent(self, query: str) -> str:
        """Run medical expert agent"""
        if not self.initialized:
            raise RuntimeError("LangChain Integration Service not initialized")
        
        try:
            if 'medical_expert' in self.agents:
                result = await self.agents['medical_expert'].arun(query)
                return result
            else:
                return "Medical expert agent not available"
                
        except Exception as e:
            logger.error("Medical agent execution failed", error=str(e))
            return f"Error: {str(e)}"
    
    async def run_document_agent(self, query: str) -> str:
        """Run document processing agent"""
        if not self.initialized:
            raise RuntimeError("LangChain Integration Service not initialized")
        
        try:
            if 'document_processor' in self.agents:
                result = await self.agents['document_processor'].arun(query)
                return result
            else:
                return "Document processor agent not available"
                
        except Exception as e:
            logger.error("Document agent execution failed", error=str(e))
            return f"Error: {str(e)}"
    
    def get_service_status(self) -> Dict[str, Any]:
        """Get service status and capabilities"""
        return {
            "initialized": self.initialized,
            "langchain_available": LANGCHAIN_AVAILABLE,
            "llm_models": list(self.llm_models.keys()),
            "chains": {
                "medical": list(self.medical_chains.keys()),
                "document": list(self.document_chains.keys()),
                "speaker": list(self.speaker_chains.keys())
            },
            "agents": list(self.agents.keys()),
            "tools": list(self.tools.keys()),
            "vector_stores": list(self.vector_stores.keys()),
            "memory_systems": list(self.memory_systems.keys())
        } 