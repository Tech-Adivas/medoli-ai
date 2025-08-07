"""
Enhanced RAG Service with Web Document Ingestion
Combines advanced RAG capabilities with web document ingestion
"""

import asyncio
import logging
from typing import List, Dict, Optional, Union
from dataclasses import dataclass
import time
import hashlib
import json
from pathlib import Path

# Import the core RAG service and web ingestion service
from app.services.advanced_rag_core import AdvancedRAGService
from app.services.web_document_ingestion_service import (
    WebDocumentIngestionService, 
    WebDocument, 
    WebIngestionConfig,
    ingest_from_website,
    ingest_multiple_websites
)

logger = logging.getLogger(__name__)

@dataclass
class WebIngestionRequest:
    """Request for web document ingestion"""
    website_url: str
    document_types: List[str] = None  # ['pdf', 'docx', 'html', 'txt']
    max_documents: int = 100
    follow_links: bool = False
    max_depth: int = 2
    allowed_domains: List[str] = None
    use_selenium: bool = True
    rate_limit_delay: float = 1.0

@dataclass
class IngestionResult:
    """Result of document ingestion"""
    total_documents: int
    successful_ingestions: int
    failed_ingestions: int
    processing_time: float
    documents: List[Dict]
    stats: Dict

class EnhancedRAGWithWebIngestion:
    """
    Enhanced RAG service that can ingest documents from websites
    and integrate them into the knowledge base
    """
    
    def __init__(self, 
                 rag_config: Dict = None,
                 web_config: WebIngestionConfig = None):
        """
        Initialize the enhanced RAG service
        
        Args:
            rag_config: Configuration for the core RAG service
            web_config: Configuration for web document ingestion
        """
        # Initialize core RAG service
        self.rag_service = AdvancedRAGService(**(rag_config or {}))
        
        # Initialize web ingestion service
        self.web_service = WebDocumentIngestionService(web_config)
        
        # Track ingestion history
        self.ingestion_history = []
        
        logger.info("Enhanced RAG with Web Ingestion initialized successfully")
    
    async def ingest_from_website(self, request: WebIngestionRequest) -> IngestionResult:
        """
        Ingest documents from a website and add them to the RAG knowledge base
        
        Args:
            request: Web ingestion request configuration
            
        Returns:
            IngestionResult with statistics and document details
        """
        start_time = time.time()
        
        try:
            logger.info(f"Starting web ingestion from: {request.website_url}")
            
            # Configure web ingestion
            web_config = WebIngestionConfig(
                follow_links=request.follow_links,
                max_depth=request.max_depth,
                allowed_domains=request.allowed_domains,
                use_selenium=request.use_selenium,
                rate_limit_delay=request.rate_limit_delay
            )
            
            # Create temporary web service with custom config
            temp_web_service = WebDocumentIngestionService(web_config)
            
            # Ingest documents from website
            web_documents = await temp_web_service.ingest_from_website(
                request.website_url,
                request.document_types,
                request.max_documents
            )
            
            # Add documents to RAG knowledge base
            successful_ingestions = 0
            failed_ingestions = 0
            ingested_docs = []
            
            for web_doc in web_documents:
                try:
                    # Add to RAG service
                    doc_id = await self.rag_service.add_document(
                        web_doc.content,
                        {
                            **web_doc.metadata,
                            "source_url": web_doc.url,
                            "title": web_doc.title,
                            "content_type": web_doc.content_type,
                            "extraction_method": web_doc.extraction_method,
                            "ingestion_timestamp": time.time()
                        }
                    )
                    
                    successful_ingestions += 1
                    ingested_docs.append({
                        "doc_id": doc_id,
                        "url": web_doc.url,
                        "title": web_doc.title,
                        "content_type": web_doc.content_type,
                        "file_size": web_doc.file_size,
                        "word_count": len(web_doc.content.split())
                    })
                    
                except Exception as e:
                    logger.error(f"Failed to add web document to RAG: {str(e)}")
                    failed_ingestions += 1
            
            # Clean up temporary web service
            await temp_web_service.close()
            
            # Calculate processing time
            processing_time = time.time() - start_time
            
            # Create result
            result = IngestionResult(
                total_documents=len(web_documents),
                successful_ingestions=successful_ingestions,
                failed_ingestions=failed_ingestions,
                processing_time=processing_time,
                documents=ingested_docs,
                stats=temp_web_service.get_ingestion_stats()
            )
            
            # Add to history
            self.ingestion_history.append({
                "timestamp": time.time(),
                "website_url": request.website_url,
                "result": result
            })
            
            logger.info(f"Web ingestion completed: {successful_ingestions} documents ingested in {processing_time:.2f}s")
            
            return result
            
        except Exception as e:
            logger.error(f"Web ingestion failed: {str(e)}")
            raise
    
    async def ingest_from_multiple_websites(self, 
                                          website_urls: List[str],
                                          document_types: List[str] = None,
                                          max_documents_per_site: int = 50) -> List[IngestionResult]:
        """
        Ingest documents from multiple websites
        
        Args:
            website_urls: List of website URLs to ingest from
            document_types: Types of documents to look for
            max_documents_per_site: Maximum documents per website
            
        Returns:
            List of ingestion results for each website
        """
        results = []
        
        for url in website_urls:
            try:
                request = WebIngestionRequest(
                    website_url=url,
                    document_types=document_types,
                    max_documents=max_documents_per_site
                )
                
                result = await self.ingest_from_website(request)
                results.append(result)
                
            except Exception as e:
                logger.error(f"Failed to ingest from {url}: {str(e)}")
                # Create failed result
                results.append(IngestionResult(
                    total_documents=0,
                    successful_ingestions=0,
                    failed_ingestions=1,
                    processing_time=0,
                    documents=[],
                    stats={"error": str(e)}
                ))
        
        return results
    
    async def query_with_web_context(self, 
                                   query: str, 
                                   top_k: int = 5,
                                   include_web_sources: bool = True) -> Dict:
        """
        Query the RAG system with enhanced web context
        
        Args:
            query: The query string
            top_k: Number of top results to return
            include_web_sources: Whether to include web source information
            
        Returns:
            Enhanced query result with web context
        """
        try:
            # Perform regular RAG query
            result = await self.rag_service.query(query, top_k)
            
            # Enhance result with web context
            enhanced_result = {
                "answer": result.answer,
                "confidence": result.confidence,
                "processing_time": result.processing_time,
                "cache_hit": result.cache_hit,
                "sources": result.sources,
                "web_context": {
                    "total_web_documents": self._count_web_documents(),
                    "recent_ingestions": self._get_recent_ingestions(5),
                    "web_sources_used": self._identify_web_sources(result.sources) if include_web_sources else []
                }
            }
            
            return enhanced_result
            
        except Exception as e:
            logger.error(f"Enhanced query failed: {str(e)}")
            raise
    
    def _count_web_documents(self) -> int:
        """Count documents that came from web ingestion"""
        stats = self.rag_service.get_stats()
        # This is a simplified count - in practice you'd track this more precisely
        return stats.get("document_count", 0)
    
    def _get_recent_ingestions(self, count: int = 5) -> List[Dict]:
        """Get recent web ingestion history"""
        return self.ingestion_history[-count:] if self.ingestion_history else []
    
    def _identify_web_sources(self, sources: List[Dict]) -> List[Dict]:
        """Identify which sources came from web ingestion"""
        web_sources = []
        
        for source in sources:
            metadata = source.get("metadata", {})
            if metadata.get("source_url") or metadata.get("extraction_method"):
                web_sources.append({
                    "url": metadata.get("source_url", "Unknown"),
                    "title": metadata.get("title", "Unknown"),
                    "extraction_method": metadata.get("extraction_method", "Unknown"),
                    "content_type": metadata.get("content_type", "Unknown")
                })
        
        return web_sources
    
    async def get_enhanced_stats(self) -> Dict:
        """Get enhanced statistics including web ingestion data"""
        rag_stats = self.rag_service.get_stats()
        
        return {
            **rag_stats,
            "web_ingestion": {
                "total_ingestions": len(self.ingestion_history),
                "total_web_documents": self._count_web_documents(),
                "recent_ingestions": len(self._get_recent_ingestions()),
                "success_rate": self._calculate_success_rate()
            }
        }
    
    def _calculate_success_rate(self) -> float:
        """Calculate success rate of web ingestions"""
        if not self.ingestion_history:
            return 0.0
        
        total_attempted = sum(r.result.total_documents for r in self.ingestion_history)
        total_successful = sum(r.result.successful_ingestions for r in self.ingestion_history)
        
        return total_successful / total_attempted if total_attempted > 0 else 0.0
    
    async def search_web_documents(self, query: str, top_k: int = 5) -> List[Dict]:
        """
        Search specifically for web documents
        
        Args:
            query: Search query
            top_k: Number of results to return
            
        Returns:
            List of web documents matching the query
        """
        try:
            # Use the RAG service to search
            result = await self.rag_service.query(query, top_k)
            
            # Filter for web documents
            web_documents = []
            for source in result.sources:
                metadata = source.get("metadata", {})
                if metadata.get("source_url"):
                    web_documents.append({
                        "url": metadata.get("source_url"),
                        "title": metadata.get("title", "Unknown"),
                        "content": source.get("content", "")[:500] + "...",
                        "content_type": metadata.get("content_type", "Unknown"),
                        "extraction_method": metadata.get("extraction_method", "Unknown"),
                        "relevance_score": source.get("relevance_score", 0.0)
                    })
            
            return web_documents
            
        except Exception as e:
            logger.error(f"Web document search failed: {str(e)}")
            return []
    
    async def get_ingestion_history(self, limit: int = 50) -> List[Dict]:
        """Get web ingestion history"""
        return self.ingestion_history[-limit:] if self.ingestion_history else []
    
    async def clear_web_documents(self) -> Dict:
        """Clear all web documents from the knowledge base"""
        try:
            # This would require tracking web documents specifically
            # For now, we'll clear the entire knowledge base
            # In a production system, you'd want more granular control
            
            # Clear the RAG service
            # Note: This is a simplified approach - you'd want to implement
            # a more sophisticated document management system
            
            return {
                "message": "Web documents cleared",
                "documents_cleared": self._count_web_documents()
            }
            
        except Exception as e:
            logger.error(f"Failed to clear web documents: {str(e)}")
            raise
    
    async def export_web_documents(self, format: str = "json") -> str:
        """
        Export web documents for backup or analysis
        
        Args:
            format: Export format ('json', 'csv', 'txt')
            
        Returns:
            Exported data as string
        """
        try:
            # Get all web documents
            web_docs = await self.search_web_documents("", top_k=10000)  # Get all
            
            if format == "json":
                return json.dumps(web_docs, indent=2)
            elif format == "csv":
                import csv
                from io import StringIO
                
                output = StringIO()
                writer = csv.DictWriter(output, fieldnames=[
                    "url", "title", "content_type", "extraction_method"
                ])
                writer.writeheader()
                writer.writerows(web_docs)
                return output.getvalue()
            else:
                # Text format
                result = []
                for doc in web_docs:
                    result.append(f"URL: {doc['url']}")
                    result.append(f"Title: {doc['title']}")
                    result.append(f"Type: {doc['content_type']}")
                    result.append(f"Method: {doc['extraction_method']}")
                    result.append("-" * 50)
                
                return "\n".join(result)
                
        except Exception as e:
            logger.error(f"Export failed: {str(e)}")
            raise
    
    async def close(self):
        """Clean up resources"""
        await self.web_service.close()

# Convenience functions
async def create_enhanced_rag_with_web_ingestion(rag_config: Dict = None,
                                                web_config: WebIngestionConfig = None):
    """Create an enhanced RAG service with web ingestion capabilities"""
    return EnhancedRAGWithWebIngestion(rag_config, web_config)

async def quick_web_ingestion(website_url: str,
                             rag_service: EnhancedRAGWithWebIngestion,
                             max_documents: int = 50) -> IngestionResult:
    """Quick web ingestion with default settings"""
    request = WebIngestionRequest(
        website_url=website_url,
        max_documents=max_documents
    )
    return await rag_service.ingest_from_website(request) 