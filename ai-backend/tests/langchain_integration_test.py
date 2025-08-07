"""
Unit tests for LangChain Integration Service
Tests the integration of LangChain with medical RAG, chains, agents, and tools
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, patch
from typing import Dict, Any

# Test imports
from app.services.langchain_integration_service import (
    LangChainIntegrationService,
    ChainType,
    AgentType,
    MedicalAnalysisOutput,
    DocumentAnalysisOutput,
    SpeakerAnalysisOutput
)
from app.services.medical_rag_service import MedicalDocumentType, RAGQuery, RAGResponse


class TestLangChainIntegrationService:
    """Test cases for LangChain Integration Service"""
    
    @pytest.fixture
    async def langchain_service(self):
        """Create a test instance of LangChainIntegrationService"""
        service = LangChainIntegrationService()
        # Mock the initialization to avoid actual API calls
        with patch.object(service, '_initialize_llm_models'), \
             patch.object(service, '_initialize_chains'), \
             patch.object(service, '_initialize_agents'), \
             patch.object(service, '_initialize_memory'), \
             patch.object(service, '_initialize_tools'), \
             patch.object(service, '_initialize_vector_stores'):
            
            await service.initialize()
            yield service
    
    @pytest.fixture
    def mock_medical_rag_service(self):
        """Mock medical RAG service"""
        mock_service = Mock()
        mock_service.initialized = True
        
        # Mock get_retriever method
        mock_retriever = Mock()
        mock_retriever.get_relevant_documents.return_value = [
            Mock(page_content="Test medical content", metadata={"title": "Test Document"})
        ]
        mock_service.get_retriever.return_value = mock_retriever
        
        # Mock query_medical_knowledge method
        mock_response = RAGResponse(
            query="test query",
            retrieved_documents=[],
            generated_response="Test medical response",
            confidence_score=0.85,
            sources_used=["Test Source"],
            processing_time_ms=100.0
        )
        mock_service.query_medical_knowledge = AsyncMock(return_value=mock_response)
        
        return mock_service
    
    def test_service_initialization(self, langchain_service):
        """Test service initialization"""
        assert langchain_service.initialized == True
        assert isinstance(langchain_service.medical_chains, dict)
        assert isinstance(langchain_service.document_chains, dict)
        assert isinstance(langchain_service.speaker_chains, dict)
        assert isinstance(langchain_service.tools, dict)
        assert isinstance(langchain_service.memory_systems, dict)
    
    @pytest.mark.asyncio
    async def test_analyze_symptoms_with_langchain(self, langchain_service):
        """Test symptom analysis with LangChain"""
        # Mock the medical chain
        mock_chain = Mock()
        mock_chain.arun = AsyncMock(return_value={
            'result': '{"symptoms": ["fever", "cough"], "possible_conditions": ["common cold"], "severity": "mild", "urgency": "routine", "recommendations": ["rest", "fluids"], "confidence": 0.85}'
        })
        langchain_service.medical_chains['symptom_analysis'] = mock_chain
        
        result = await langchain_service.analyze_symptoms_with_langchain(
            symptoms="fever and cough",
            context="Patient has been feeling unwell for 2 days"
        )
        
        assert "symptoms" in result
        assert "possible_conditions" in result
        assert "severity" in result
        assert "urgency" in result
        assert "recommendations" in result
        assert "confidence" in result
    
    @pytest.mark.asyncio
    async def test_process_document_with_langchain(self, langchain_service):
        """Test document processing with LangChain"""
        # Mock the document chain
        mock_chain = Mock()
        mock_chain.arun = AsyncMock(return_value={
            'result': '{"languages": ["English"], "content_summary": "Test summary", "key_topics": ["topic1"], "sentiment": "positive", "confidence": 0.85}'
        })
        langchain_service.document_chains['content_analysis'] = mock_chain
        
        result = await langchain_service.process_document_with_langchain(
            content="This is a test document content",
            languages=["English"]
        )
        
        assert "languages" in result
        assert "content_summary" in result
        assert "key_topics" in result
        assert "sentiment" in result
        assert "confidence" in result
    
    @pytest.mark.asyncio
    async def test_analyze_speakers_with_langchain(self, langchain_service):
        """Test speaker analysis with LangChain"""
        # Mock the speaker chain
        mock_chain = Mock()
        mock_chain.arun = AsyncMock(return_value={
            'result': '{"speakers": ["speaker1", "speaker2"], "languages": ["English"], "transcription": "Hello world", "sentiment_analysis": {"speaker1": "positive"}, "confidence": 0.85}'
        })
        langchain_service.speaker_chains['audio_analysis'] = mock_chain
        
        result = await langchain_service.analyze_speakers_with_langchain(
            transcription="Hello world",
            audio_context="Test audio context"
        )
        
        assert "speakers" in result
        assert "languages" in result
        assert "transcription" in result
        assert "sentiment_analysis" in result
        assert "confidence" in result
    
    @pytest.mark.asyncio
    async def test_summarize_document_with_langchain(self, langchain_service):
        """Test document summarization with LangChain"""
        # Mock the summarization chain
        mock_chain = Mock()
        mock_chain.arun = AsyncMock(return_value={
            'output_text': 'This is a summary of the document'
        })
        langchain_service.document_chains['document_summarization'] = mock_chain
        
        result = await langchain_service.summarize_document_with_langchain(
            content="This is a long document content that needs to be summarized"
        )
        
        assert "summary" in result
        assert "confidence" in result
    
    @pytest.mark.asyncio
    async def test_conversational_medical_query(self, langchain_service):
        """Test conversational medical query with memory"""
        # Mock the conversational chain
        mock_chain = Mock()
        mock_chain.arun = AsyncMock(return_value={
            'answer': 'This is a medical answer',
            'source_documents': [Mock(metadata={'title': 'Medical Source'})]
        })
        langchain_service.medical_chains['conversational_medical'] = mock_chain
        
        result = await langchain_service.conversational_medical_query(
            question="What are the symptoms of diabetes?",
            chat_history=["Previous question", "Previous answer"]
        )
        
        assert "answer" in result
        assert "sources_used" in result
        assert "confidence" in result
    
    @pytest.mark.asyncio
    async def test_analyze_symptoms_tool(self, langchain_service, mock_medical_rag_service):
        """Test symptom analysis tool"""
        langchain_service.medical_rag_service = mock_medical_rag_service
        
        result = await langchain_service._analyze_symptoms_tool("fever and headache")
        
        assert "Test medical response" in result
        mock_medical_rag_service.query_medical_knowledge.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_check_drug_interactions_tool(self, langchain_service, mock_medical_rag_service):
        """Test drug interaction checking tool"""
        langchain_service.medical_rag_service = mock_medical_rag_service
        
        result = await langchain_service._check_drug_interactions_tool("aspirin and ibuprofen")
        
        assert "Test medical response" in result
        mock_medical_rag_service.query_medical_knowledge.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_analyze_document_tool(self, langchain_service):
        """Test document analysis tool"""
        # Mock the document processing method
        langchain_service.process_document_with_langchain = AsyncMock(return_value={
            "analysis": "Document analysis result",
            "confidence": 0.85
        })
        
        result = await langchain_service._analyze_document_tool("Test document content")
        
        assert "Document analysis result" in result
    
    @pytest.mark.asyncio
    async def test_detect_languages_tool(self, langchain_service):
        """Test language detection tool"""
        # Test English text
        result = await langchain_service._detect_languages_tool("This is English text")
        assert "English" in result
        
        # Test Hindi text (Devanagari script)
        hindi_text = "नमस्ते दुनिया"  # Hello world in Hindi
        result = await langchain_service._detect_languages_tool(hindi_text)
        assert "Hindi" in result
    
    @pytest.mark.asyncio
    async def test_analyze_speakers_tool(self, langchain_service):
        """Test speaker analysis tool"""
        # Mock the speaker analysis method
        langchain_service.analyze_speakers_with_langchain = AsyncMock(return_value={
            "analysis": "Speaker analysis result",
            "confidence": 0.85
        })
        
        result = await langchain_service._analyze_speakers_tool("Audio transcription data")
        
        assert "Speaker analysis result" in result
    
    @pytest.mark.asyncio
    async def test_process_transcription_tool(self, langchain_service):
        """Test transcription processing tool"""
        # Mock the speaker analysis method
        langchain_service.analyze_speakers_with_langchain = AsyncMock(return_value={
            "analysis": "Transcription processing result",
            "confidence": 0.85
        })
        
        result = await langchain_service._process_transcription_tool("Audio transcription")
        
        assert "Transcription processing result" in result
    
    @pytest.mark.asyncio
    async def test_analyze_sentiment_tool(self, langchain_service):
        """Test sentiment analysis tool"""
        # Mock the document processing method
        langchain_service.process_document_with_langchain = AsyncMock(return_value={
            "sentiment": "positive",
            "confidence": 0.85
        })
        
        result = await langchain_service._analyze_sentiment_tool("I am feeling great today!")
        
        assert "Positive" in result
    
    @pytest.mark.asyncio
    async def test_search_medical_knowledge_tool(self, langchain_service, mock_medical_rag_service):
        """Test medical knowledge search tool"""
        langchain_service.medical_rag_service = mock_medical_rag_service
        
        result = await langchain_service._search_medical_knowledge_tool("diabetes symptoms")
        
        assert "Test medical response" in result
        mock_medical_rag_service.query_medical_knowledge.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_summarize_content_tool(self, langchain_service):
        """Test content summarization tool"""
        # Mock the summarization method
        langchain_service.summarize_document_with_langchain = AsyncMock(return_value={
            "summary": "This is a summary of the content",
            "confidence": 0.85
        })
        
        result = await langchain_service._summarize_content_tool("Long content to summarize")
        
        assert "This is a summary of the content" in result
    
    def test_get_service_status(self, langchain_service):
        """Test service status retrieval"""
        status = langchain_service.get_service_status()
        
        assert "initialized" in status
        assert "llm_models" in status
        assert "chains" in status
        assert "agents" in status
        assert "tools" in status
        assert "memory_systems" in status
        assert "vector_stores" in status
        assert "performance_metrics" in status
    
    @pytest.mark.asyncio
    async def test_run_medical_agent(self, langchain_service):
        """Test medical agent execution"""
        # Mock the agent
        mock_agent = Mock()
        mock_agent.run.return_value = "Medical agent response"
        langchain_service.agents['medical_expert'] = mock_agent
        
        result = await langchain_service.run_medical_agent("What are the symptoms of diabetes?")
        
        assert "Medical agent response" in result
    
    @pytest.mark.asyncio
    async def test_run_document_agent(self, langchain_service):
        """Test document agent execution"""
        # Mock the agent
        mock_agent = Mock()
        mock_agent.run.return_value = "Document agent response"
        langchain_service.agents['document_processor'] = mock_agent
        
        result = await langchain_service.run_document_agent("Analyze this document")
        
        assert "Document agent response" in result
    
    @pytest.mark.asyncio
    async def test_error_handling_symptom_analysis(self, langchain_service):
        """Test error handling in symptom analysis"""
        # Mock chain that raises an exception
        mock_chain = Mock()
        mock_chain.arun = AsyncMock(side_effect=Exception("Test error"))
        langchain_service.medical_chains['symptom_analysis'] = mock_chain
        
        result = await langchain_service.analyze_symptoms_with_langchain("test symptoms")
        
        assert "error" in result
        assert "Test error" in result["error"]
    
    @pytest.mark.asyncio
    async def test_error_handling_document_processing(self, langchain_service):
        """Test error handling in document processing"""
        # Mock chain that raises an exception
        mock_chain = Mock()
        mock_chain.arun = AsyncMock(side_effect=Exception("Test error"))
        langchain_service.document_chains['content_analysis'] = mock_chain
        
        result = await langchain_service.process_document_with_langchain("test content", ["en"])
        
        assert "error" in result
        assert "Test error" in result["error"]
    
    @pytest.mark.asyncio
    async def test_error_handling_speaker_analysis(self, langchain_service):
        """Test error handling in speaker analysis"""
        # Mock chain that raises an exception
        mock_chain = Mock()
        mock_chain.arun = AsyncMock(side_effect=Exception("Test error"))
        langchain_service.speaker_chains['audio_analysis'] = mock_chain
        
        result = await langchain_service.analyze_speakers_with_langchain("test transcription")
        
        assert "error" in result
        assert "Test error" in result["error"]
    
    def test_chain_type_enum(self):
        """Test ChainType enum values"""
        assert ChainType.CONVERSATION.value == "conversation"
        assert ChainType.RETRIEVAL_QA.value == "retrieval_qa"
        assert ChainType.SUMMARIZATION.value == "summarization"
        assert ChainType.TRANSLATION.value == "translation"
        assert ChainType.SENTIMENT_ANALYSIS.value == "sentiment_analysis"
        assert ChainType.MEDICAL_ANALYSIS.value == "medical_analysis"
        assert ChainType.DOCUMENT_PROCESSING.value == "document_processing"
        assert ChainType.SPEAKER_ANALYSIS.value == "speaker_analysis"
    
    def test_agent_type_enum(self):
        """Test AgentType enum values"""
        assert AgentType.ZERO_SHOT.value == "zero_shot"
        assert AgentType.CONVERSATIONAL.value == "conversational"
        assert AgentType.REACT.value == "react"
        assert AgentType.MEDICAL_EXPERT.value == "medical_expert"
        assert AgentType.DOCUMENT_PROCESSOR.value == "document_processor"
        assert AgentType.SPEAKER_ANALYZER.value == "speaker_analyzer"
    
    def test_medical_analysis_output_schema(self):
        """Test MedicalAnalysisOutput schema"""
        output = MedicalAnalysisOutput(
            symptoms=["fever", "cough"],
            possible_conditions=["common cold"],
            severity="mild",
            urgency="routine",
            recommendations=["rest", "fluids"],
            confidence=0.85
        )
        
        assert output.symptoms == ["fever", "cough"]
        assert output.possible_conditions == ["common cold"]
        assert output.severity == "mild"
        assert output.urgency == "routine"
        assert output.recommendations == ["rest", "fluids"]
        assert output.confidence == 0.85
    
    def test_document_analysis_output_schema(self):
        """Test DocumentAnalysisOutput schema"""
        output = DocumentAnalysisOutput(
            languages=["English"],
            content_summary="Test summary",
            key_topics=["topic1", "topic2"],
            sentiment="positive",
            confidence=0.85
        )
        
        assert output.languages == ["English"]
        assert output.content_summary == "Test summary"
        assert output.key_topics == ["topic1", "topic2"]
        assert output.sentiment == "positive"
        assert output.confidence == 0.85
    
    def test_speaker_analysis_output_schema(self):
        """Test SpeakerAnalysisOutput schema"""
        output = SpeakerAnalysisOutput(
            speakers=["speaker1", "speaker2"],
            languages=["English"],
            transcription="Hello world",
            sentiment_analysis={"speaker1": "positive", "speaker2": "neutral"},
            confidence=0.85
        )
        
        assert output.speakers == ["speaker1", "speaker2"]
        assert output.languages == ["English"]
        assert output.transcription == "Hello world"
        assert output.sentiment_analysis == {"speaker1": "positive", "speaker2": "neutral"}
        assert output.confidence == 0.85


if __name__ == "__main__":
    pytest.main([__file__]) 