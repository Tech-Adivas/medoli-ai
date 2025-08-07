"""
Verified Web Ingestion Service
Integrates content verification to ensure authenticity and prevent hallucinations
"""

import asyncio
import logging
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
import time
from datetime import datetime

# Import the base web ingestion and verification services
from app.services.web_document_ingestion_service import (
    WebDocumentIngestionService, 
    WebDocument, 
    WebIngestionConfig
)
from app.services.content_verification_service import (
    ContentVerificationService,
    VerificationResult,
    verify_content,
    verify_multiple_contents
)

logger = logging.getLogger(__name__)

@dataclass
class VerifiedWebDocument:
    """Verified web document with authenticity assessment"""
    original_document: WebDocument
    verification_result: VerificationResult
    is_approved: bool
    approval_reason: str
    verification_timestamp: datetime

@dataclass
class VerifiedIngestionConfig:
    """Configuration for verified web ingestion"""
    # Web ingestion config
    web_config: WebIngestionConfig
    
    # Verification thresholds
    min_credibility_score: float = 0.6
    min_quality_score: float = 0.5
    require_ssl: bool = True
    require_contact_info: bool = False
    max_warnings: int = 3
    
    # Verification options
    enable_cross_reference: bool = True
    enable_hallucination_detection: bool = True
    enable_consistency_check: bool = True
    
    # Content filtering
    filter_low_quality: bool = True
    filter_unreliable_sources: bool = True
    filter_potential_hallucinations: bool = True

@dataclass
class VerifiedIngestionResult:
    """Result of verified web ingestion"""
    total_documents_found: int
    documents_verified: int
    documents_approved: int
    documents_rejected: int
    processing_time: float
    verification_time: float
    approved_documents: List[VerifiedWebDocument]
    rejected_documents: List[Tuple[WebDocument, VerificationResult, str]]
    verification_stats: Dict

class VerifiedWebIngestionService:
    """
    Web ingestion service with integrated content verification
    Ensures authenticity and prevents hallucinations
    """
    
    def __init__(self, config: VerifiedIngestionConfig = None):
        self.config = config or VerifiedIngestionConfig(WebIngestionConfig())
        self.web_service = WebDocumentIngestionService(self.config.web_config)
        self.verification_service = ContentVerificationService()
        
        # Statistics
        self.ingestion_stats = {
            "total_ingestions": 0,
            "total_documents_found": 0,
            "total_documents_verified": 0,
            "total_documents_approved": 0,
            "total_documents_rejected": 0,
            "average_verification_time": 0.0,
            "average_credibility_score": 0.0,
            "rejection_reasons": {}
        }
        
        logger.info("Verified Web Ingestion Service initialized")
    
    async def ingest_from_website_verified(self, 
                                         website_url: str,
                                         document_types: List[str] = None,
                                         max_documents: int = 100) -> VerifiedIngestionResult:
        """
        Ingest documents from website with verification
        
        Args:
            website_url: URL of the website to ingest from
            document_types: Types of documents to look for
            max_documents: Maximum number of documents to process
            
        Returns:
            VerifiedIngestionResult with verification details
        """
        start_time = time.time()
        
        try:
            logger.info(f"Starting verified web ingestion from: {website_url}")
            
            # Step 1: Ingest documents from website
            web_documents = await self.web_service.ingest_from_website(
                website_url,
                document_types,
                max_documents
            )
            
            logger.info(f"Found {len(web_documents)} documents, starting verification...")
            
            # Step 2: Verify all documents
            verification_start = time.time()
            verified_documents = await self._verify_documents(web_documents)
            verification_time = time.time() - verification_start
            
            # Step 3: Apply approval criteria
            approved_docs, rejected_docs = await self._apply_approval_criteria(verified_documents)
            
            # Step 4: Update statistics
            processing_time = time.time() - start_time
            self._update_statistics(len(web_documents), len(verified_documents), 
                                  len(approved_docs), rejected_docs, verification_time)
            
            # Create result
            result = VerifiedIngestionResult(
                total_documents_found=len(web_documents),
                documents_verified=len(verified_documents),
                documents_approved=len(approved_docs),
                documents_rejected=len(rejected_docs),
                processing_time=processing_time,
                verification_time=verification_time,
                approved_documents=approved_docs,
                rejected_documents=rejected_docs,
                verification_stats=self._get_verification_stats(verified_documents)
            )
            
            logger.info(f"Verified ingestion completed: {len(approved_docs)} approved, {len(rejected_docs)} rejected")
            
            return result
            
        except Exception as e:
            logger.error(f"Verified web ingestion failed: {str(e)}")
            raise
    
    async def _verify_documents(self, web_documents: List[WebDocument]) -> List[Tuple[WebDocument, VerificationResult]]:
        """Verify all documents"""
        verified_documents = []
        
        # Create verification tasks
        verification_tasks = []
        for doc in web_documents:
            task = self.verification_service.verify_content_authenticity(
                doc.content, doc.url, doc.content_type
            )
            verification_tasks.append((doc, task))
        
        # Execute verification tasks
        for doc, task in verification_tasks:
            try:
                verification_result = await task
                verified_documents.append((doc, verification_result))
            except Exception as e:
                logger.error(f"Verification failed for {doc.url}: {str(e)}")
                # Create failed verification result
                failed_result = VerificationResult(
                    is_authentic=False,
                    confidence_score=0.0,
                    verification_methods=["error"],
                    warnings=[f"Verification failed: {str(e)}"],
                    metadata={"error": str(e)},
                    source_credibility=0.0,
                    content_quality=0.0,
                    last_verified=datetime.now()
                )
                verified_documents.append((doc, failed_result))
        
        return verified_documents
    
    async def _apply_approval_criteria(self, 
                                     verified_documents: List[Tuple[WebDocument, VerificationResult]]) -> Tuple[List[VerifiedWebDocument], List[Tuple[WebDocument, VerificationResult, str]]]:
        """Apply approval criteria to verified documents"""
        approved_docs = []
        rejected_docs = []
        
        for doc, verification_result in verified_documents:
            is_approved, reason = self._check_approval_criteria(doc, verification_result)
            
            if is_approved:
                verified_doc = VerifiedWebDocument(
                    original_document=doc,
                    verification_result=verification_result,
                    is_approved=True,
                    approval_reason=reason,
                    verification_timestamp=datetime.now()
                )
                approved_docs.append(verified_doc)
            else:
                rejected_docs.append((doc, verification_result, reason))
        
        return approved_docs, rejected_docs
    
    def _check_approval_criteria(self, 
                               doc: WebDocument, 
                               verification_result: VerificationResult) -> Tuple[bool, str]:
        """Check if document meets approval criteria"""
        reasons = []
        
        # Check credibility score
        if verification_result.confidence_score < self.config.min_credibility_score:
            reasons.append(f"Low confidence score: {verification_result.confidence_score:.3f}")
        
        # Check content quality
        if verification_result.content_quality < self.config.min_quality_score:
            reasons.append(f"Low content quality: {verification_result.content_quality:.3f}")
        
        # Check SSL requirement
        if self.config.require_ssl:
            source_cred = verification_result.metadata.get("source_credibility", {})
            if not source_cred.get("ssl_valid", False):
                reasons.append("No SSL certificate")
        
        # Check contact info requirement
        if self.config.require_contact_info:
            source_cred = verification_result.metadata.get("source_credibility", {})
            if not source_cred.get("has_contact_info", False):
                reasons.append("No contact information")
        
        # Check warning count
        if len(verification_result.warnings) > self.config.max_warnings:
            reasons.append(f"Too many warnings: {len(verification_result.warnings)}")
        
        # Check for specific rejection criteria
        if self.config.filter_unreliable_sources:
            if verification_result.source_credibility < 0.3:
                reasons.append("Unreliable source")
        
        if self.config.filter_potential_hallucinations:
            hallucination_score = verification_result.metadata.get("hallucination_score", 0.5)
            if hallucination_score < 0.4:
                reasons.append("Potential hallucination indicators")
        
        if self.config.filter_low_quality:
            if verification_result.content_quality < 0.4:
                reasons.append("Very low content quality")
        
        # Determine approval
        is_approved = len(reasons) == 0
        reason = "Approved" if is_approved else "; ".join(reasons)
        
        return is_approved, reason
    
    def _update_statistics(self, 
                          total_found: int, 
                          total_verified: int, 
                          total_approved: int, 
                          rejected_docs: List, 
                          verification_time: float):
        """Update ingestion statistics"""
        self.ingestion_stats["total_ingestions"] += 1
        self.ingestion_stats["total_documents_found"] += total_found
        self.ingestion_stats["total_documents_verified"] += total_verified
        self.ingestion_stats["total_documents_approved"] += total_approved
        self.ingestion_stats["total_documents_rejected"] += len(rejected_docs)
        
        # Update average verification time
        current_avg = self.ingestion_stats["average_verification_time"]
        total_ingestions = self.ingestion_stats["total_ingestions"]
        
        if total_ingestions == 1:
            self.ingestion_stats["average_verification_time"] = verification_time
        else:
            self.ingestion_stats["average_verification_time"] = (
                (current_avg * (total_ingestions - 1) + verification_time) / total_ingestions
            )
        
        # Update rejection reasons
        for _, _, reason in rejected_docs:
            self.ingestion_stats["rejection_reasons"][reason] = \
                self.ingestion_stats["rejection_reasons"].get(reason, 0) + 1
    
    def _get_verification_stats(self, verified_documents: List[Tuple[WebDocument, VerificationResult]]) -> Dict:
        """Get verification statistics"""
        if not verified_documents:
            return {}
        
        confidence_scores = [result.confidence_score for _, result in verified_documents]
        quality_scores = [result.content_quality for _, result in verified_documents]
        credibility_scores = [result.source_credibility for _, result in verified_documents]
        
        return {
            "average_confidence_score": sum(confidence_scores) / len(confidence_scores),
            "average_quality_score": sum(quality_scores) / len(quality_scores),
            "average_credibility_score": sum(credibility_scores) / len(credibility_scores),
            "min_confidence_score": min(confidence_scores),
            "max_confidence_score": max(confidence_scores),
            "total_warnings": sum(len(result.warnings) for _, result in verified_documents),
            "verification_methods_used": list(set(
                method for _, result in verified_documents 
                for method in result.verification_methods
            ))
        }
    
    async def get_approved_documents_content(self, 
                                           verified_result: VerifiedIngestionResult) -> List[str]:
        """Get content from approved documents only"""
        return [doc.original_document.content for doc in verified_result.approved_documents]
    
    async def get_approved_documents_metadata(self, 
                                            verified_result: VerifiedIngestionResult) -> List[Dict]:
        """Get metadata from approved documents only"""
        metadata_list = []
        for doc in verified_result.approved_documents:
            metadata = {
                "url": doc.original_document.url,
                "title": doc.original_document.title,
                "content_type": doc.original_document.content_type,
                "verification_confidence": doc.verification_result.confidence_score,
                "source_credibility": doc.verification_result.source_credibility,
                "content_quality": doc.verification_result.content_quality,
                "approval_reason": doc.approval_reason,
                "verification_timestamp": doc.verification_timestamp.isoformat()
            }
            metadata_list.append(metadata)
        
        return metadata_list
    
    async def get_rejection_summary(self, 
                                  verified_result: VerifiedIngestionResult) -> Dict:
        """Get summary of rejection reasons"""
        rejection_summary = {}
        
        for _, _, reason in verified_result.rejected_documents:
            rejection_summary[reason] = rejection_summary.get(reason, 0) + 1
        
        return {
            "total_rejected": len(verified_result.rejected_documents),
            "rejection_reasons": rejection_summary,
            "rejection_rate": len(verified_result.rejected_documents) / verified_result.total_documents_found if verified_result.total_documents_found > 0 else 0
        }
    
    def get_ingestion_statistics(self) -> Dict:
        """Get comprehensive ingestion statistics"""
        return {
            **self.ingestion_stats,
            "approval_rate": (
                self.ingestion_stats["total_documents_approved"] / 
                self.ingestion_stats["total_documents_verified"]
                if self.ingestion_stats["total_documents_verified"] > 0 else 0
            ),
            "verification_service_stats": self.verification_service.get_verification_stats()
        }
    
    async def close(self):
        """Clean up resources"""
        await self.web_service.close()
        await self.verification_service.close()

# Convenience functions
async def ingest_from_website_verified(website_url: str,
                                     config: VerifiedIngestionConfig = None,
                                     document_types: List[str] = None,
                                     max_documents: int = 100) -> VerifiedIngestionResult:
    """Convenience function for verified web ingestion"""
    service = VerifiedWebIngestionService(config)
    try:
        result = await service.ingest_from_website_verified(website_url, document_types, max_documents)
        return result
    finally:
        await service.close()

async def verify_and_filter_documents(web_documents: List[WebDocument],
                                    config: VerifiedIngestionConfig = None) -> Tuple[List[VerifiedWebDocument], List[Tuple[WebDocument, VerificationResult, str]]]:
    """Verify and filter existing web documents"""
    service = VerifiedWebIngestionService(config)
    try:
        verified_documents = await service._verify_documents(web_documents)
        approved_docs, rejected_docs = await service._apply_approval_criteria(verified_documents)
        return approved_docs, rejected_docs
    finally:
        await service.close() 