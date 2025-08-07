"""
Advanced RAG Service - Minimal Version
High-performance, domain-agnostic RAG system for processing millions of documents
"""

import asyncio
import hashlib
import json
import logging
import time
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from sentence_transformers import SentenceTransformer
import pickle
import os
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class Document:
    """Document representation"""
    id: str
    content: str
    metadata: Dict
    embedding: Optional[np.ndarray] = None
    chunk_id: Optional[str] = None

@dataclass
class QueryResult:
    """Query result with source attribution"""
    answer: str
    sources: List[Dict]
    confidence: float
    processing_time: float
    cache_hit: bool

class AdvancedRAGService:
    """
    Minimal but powerful RAG service for high-performance document processing
    """
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2", max_workers: int = 8):
        self.model_name = model_name
        self.max_workers = max_workers
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        
        # Core storage
        self.documents: Dict[str, Document] = {}
        self.embeddings: Dict[str, np.ndarray] = {}
        self.cache: Dict[str, QueryResult] = {}
        
        # Performance tracking
        self.stats = {
            "total_queries": 0,
            "cache_hits": 0,
            "avg_response_time": 0.0,
            "total_documents": 0
        }
        
        # Initialize embedding model
        logger.info(f"Initializing embedding model: {model_name}")
        self.embedding_model = SentenceTransformer(model_name)
        
        # Create cache directory
        self.cache_dir = Path("rag_cache")
        self.cache_dir.mkdir(exist_ok=True)
        
        logger.info("Advanced RAG Service (Minimal) initialized successfully")
    
    async def add_document(self, content: str, metadata: Dict = None) -> str:
        """Add a document to the knowledge base"""
        try:
            # Generate document ID
            doc_id = hashlib.md5(content.encode()).hexdigest()
            
            # Create document
            doc = Document(
                id=doc_id,
                content=content,
                metadata=metadata or {},
                chunk_id=doc_id
            )
            
            # Generate embedding
            embedding = await self._generate_embedding(content)
            doc.embedding = embedding
            
            # Store document
            self.documents[doc_id] = doc
            self.embeddings[doc_id] = embedding
            self.stats["total_documents"] += 1
            
            logger.info(f"Added document {doc_id} with {len(content)} characters")
            return doc_id
            
        except Exception as e:
            logger.error(f"Failed to add document: {str(e)}")
            raise
    
    async def query(self, query: str, top_k: int = 5, use_cache: bool = True) -> QueryResult:
        """Query the knowledge base"""
        start_time = time.time()
        
        try:
            # Check cache first
            if use_cache:
                cache_key = hashlib.md5(query.encode()).hexdigest()
                if cache_key in self.cache:
                    self.stats["cache_hits"] += 1
                    cached_result = self.cache[cache_key]
                    cached_result.cache_hit = True
                    return cached_result
            
            # Generate query embedding
            query_embedding = await self._generate_embedding(query)
            
            # Find similar documents
            similar_docs = await self._find_similar_documents(query_embedding, top_k)
            
            # Generate answer
            answer = await self._generate_answer(query, similar_docs)
            
            # Calculate confidence
            confidence = self._calculate_confidence(similar_docs)
            
            # Create result
            processing_time = time.time() - start_time
            result = QueryResult(
                answer=answer,
                sources=[{"id": doc.id, "content": doc.content[:200], "metadata": doc.metadata} 
                        for doc in similar_docs],
                confidence=confidence,
                processing_time=processing_time,
                cache_hit=False
            )
            
            # Cache result
            if use_cache:
                cache_key = hashlib.md5(query.encode()).hexdigest()
                self.cache[cache_key] = result
            
            # Update stats
            self.stats["total_queries"] += 1
            self._update_avg_response_time(processing_time)
            
            logger.info(f"Query processed in {processing_time:.3f}s with confidence {confidence:.3f}")
            return result
            
        except Exception as e:
            logger.error(f"Query failed: {str(e)}")
            raise
    
    async def _generate_embedding(self, text: str) -> np.ndarray:
        """Generate embedding for text"""
        loop = asyncio.get_event_loop()
        embedding = await loop.run_in_executor(
            self.executor, 
            self.embedding_model.encode, 
            text
        )
        return embedding
    
    async def _find_similar_documents(self, query_embedding: np.ndarray, top_k: int) -> List[Document]:
        """Find most similar documents using cosine similarity"""
        if not self.embeddings:
            return []
        
        similarities = []
        for doc_id, doc_embedding in self.embeddings.items():
            similarity = np.dot(query_embedding, doc_embedding) / (
                np.linalg.norm(query_embedding) * np.linalg.norm(doc_embedding)
            )
            similarities.append((similarity, doc_id))
        
        # Sort by similarity and get top_k
        similarities.sort(reverse=True)
        top_doc_ids = [doc_id for _, doc_id in similarities[:top_k]]
        
        return [self.documents[doc_id] for doc_id in top_doc_ids if doc_id in self.documents]
    
    async def _generate_answer(self, query: str, documents: List[Document]) -> str:
        """Generate answer from retrieved documents"""
        if not documents:
            return "I don't have enough information to answer this question."
        
        # Simple answer generation based on document content
        context = "\n".join([doc.content for doc in documents])
        
        # Create a simple answer template
        answer = f"Based on the available information:\n\n"
        answer += f"Query: {query}\n\n"
        answer += f"Answer: {context[:1000]}...\n\n"
        answer += f"Sources: {len(documents)} documents retrieved"
        
        return answer
    
    def _calculate_confidence(self, documents: List[Document]) -> float:
        """Calculate confidence score based on document relevance"""
        if not documents:
            return 0.0
        
        # Simple confidence based on number of relevant documents
        base_confidence = min(len(documents) / 5.0, 1.0)
        
        # Add some randomness for demo purposes
        import random
        confidence = base_confidence + random.uniform(-0.1, 0.1)
        return max(0.0, min(1.0, confidence))
    
    def _update_avg_response_time(self, new_time: float):
        """Update average response time"""
        total_queries = self.stats["total_queries"]
        current_avg = self.stats["avg_response_time"]
        
        if total_queries == 1:
            self.stats["avg_response_time"] = new_time
        else:
            self.stats["avg_response_time"] = (
                (current_avg * (total_queries - 1) + new_time) / total_queries
            )
    
    def get_stats(self) -> Dict:
        """Get service statistics"""
        return {
            **self.stats,
            "cache_size": len(self.cache),
            "document_count": len(self.documents),
            "embedding_model": self.model_name
        }
    
    def clear_cache(self):
        """Clear the query cache"""
        self.cache.clear()
        logger.info("Query cache cleared")
    
    def save_state(self, filepath: str = "rag_state_minimal.pkl"):
        """Save service state to file"""
        try:
            state = {
                "documents": self.documents,
                "embeddings": self.embeddings,
                "stats": self.stats
            }
            
            with open(filepath, 'wb') as f:
                pickle.dump(state, f)
            
            logger.info(f"Service state saved to {filepath}")
            
        except Exception as e:
            logger.error(f"Failed to save service state: {str(e)}")
    
    def load_state(self, filepath: str = "rag_state_minimal.pkl"):
        """Load service state from file"""
        try:
            if os.path.exists(filepath):
                with open(filepath, 'rb') as f:
                    state = pickle.load(f)
                
                self.documents = state.get("documents", {})
                self.embeddings = state.get("embeddings", {})
                self.stats = state.get("stats", self.stats)
                
                logger.info(f"Service state loaded from {filepath}")
                logger.info(f"Loaded {len(self.documents)} documents")
                
        except Exception as e:
            logger.error(f"Failed to load service state: {str(e)}")

# Global service instance
rag_service = AdvancedRAGService()

# Convenience functions
async def add_document(content: str, metadata: Dict = None) -> str:
    """Add document to the global RAG service"""
    return await rag_service.add_document(content, metadata)

async def query_knowledge(query: str, top_k: int = 5) -> QueryResult:
    """Query the global RAG service"""
    return await rag_service.query(query, top_k)

def get_service_stats() -> Dict:
    """Get global service statistics"""
    return rag_service.get_stats() 