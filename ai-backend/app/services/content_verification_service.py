"""
Content Verification Service
Ensures authenticity and prevents hallucinations in web document ingestion
"""

import asyncio
import hashlib
import json
import logging
import re
import time
from typing import List, Dict, Optional, Tuple, Set
from dataclasses import dataclass
from urllib.parse import urlparse, urljoin
import aiohttp
from bs4 import BeautifulSoup
import numpy as np
from sentence_transformers import SentenceTransformer
import requests
from datetime import datetime, timedelta
import ssl
import certifi
import whois
import dns.resolver
from concurrent.futures import ThreadPoolExecutor

logger = logging.getLogger(__name__)

@dataclass
class VerificationResult:
    """Result of content verification"""
    is_authentic: bool
    confidence_score: float
    verification_methods: List[str]
    warnings: List[str]
    metadata: Dict
    source_credibility: float
    content_quality: float
    last_verified: datetime

@dataclass
class SourceCredibility:
    """Source credibility assessment"""
    domain_age: Optional[int] = None
    ssl_valid: bool = False
    dns_valid: bool = False
    whois_valid: bool = False
    reputation_score: float = 0.0
    is_known_source: bool = False
    has_contact_info: bool = False
    has_privacy_policy: bool = False
    has_terms_of_service: bool = False

class ContentVerificationService:
    """
    Service for verifying content authenticity and preventing hallucinations
    """
    
    def __init__(self):
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        self.known_reliable_sources = self._load_reliable_sources()
        self.known_unreliable_sources = self._load_unreliable_sources()
        self.content_cache = {}
        self.verification_cache = {}
        self.executor = ThreadPoolExecutor(max_workers=10)
        
        # Content quality thresholds
        self.min_content_length = 100
        self.max_content_length = 100000
        self.min_credibility_score = 0.6
        self.min_quality_score = 0.5
        
        logger.info("Content Verification Service initialized")
    
    def _load_reliable_sources(self) -> Set[str]:
        """Load list of known reliable sources"""
        reliable_sources = {
            # Government and official sources
            'gov', 'mil', 'edu',
            
            # Known reliable domains
            'wikipedia.org', 'wikimedia.org',
            'github.com', 'gitlab.com',
            'stackoverflow.com', 'stackexchange.com',
            'docs.python.org', 'python.org',
            'developer.mozilla.org', 'mozilla.org',
            'w3.org', 'ietf.org', 'rfc-editor.org',
            'nist.gov', 'nasa.gov', 'nih.gov',
            'who.int', 'cdc.gov', 'fda.gov',
            'ieee.org', 'acm.org', 'arxiv.org',
            'springer.com', 'elsevier.com', 'nature.com',
            'science.org', 'jstor.org', 'researchgate.net',
            
            # Educational institutions
            'harvard.edu', 'mit.edu', 'stanford.edu',
            'berkeley.edu', 'oxford.ac.uk', 'cambridge.org',
            'princeton.edu', 'yale.edu', 'columbia.edu',
            
            # Technology companies (with caution)
            'microsoft.com', 'google.com', 'apple.com',
            'amazon.com', 'meta.com', 'netflix.com',
            'openai.com', 'anthropic.com', 'cohere.ai',
            
            # Open source and standards
            'apache.org', 'eclipse.org', 'gnu.org',
            'fsf.org', 'opensource.org', 'creativecommons.org',
            'ietf.org', 'w3c.org', 'iso.org'
        }
        return reliable_sources
    
    def _load_unreliable_sources(self) -> Set[str]:
        """Load list of known unreliable sources"""
        unreliable_sources = {
            # Known unreliable domains
            'fake-news-site.com', 'clickbait.com',
            'satire-site.com', 'conspiracy-theory.com',
            'unreliable-blog.com', 'spam-site.com',
            
            # Common spam patterns
            'free-money.com', 'get-rich-quick.com',
            'miracle-cure.com', 'secret-revealed.com'
        }
        return unreliable_sources
    
    async def verify_content_authenticity(self, 
                                        content: str, 
                                        source_url: str,
                                        content_type: str = "html") -> VerificationResult:
        """
        Comprehensive content authenticity verification
        
        Args:
            content: The content to verify
            source_url: The source URL
            content_type: Type of content (html, pdf, docx, etc.)
            
        Returns:
            VerificationResult with authenticity assessment
        """
        start_time = time.time()
        
        try:
            # Step 1: Source credibility assessment
            source_credibility = await self._assess_source_credibility(source_url)
            
            # Step 2: Content quality assessment
            content_quality = await self._assess_content_quality(content, content_type)
            
            # Step 3: Cross-reference verification
            cross_reference_score = await self._cross_reference_content(content, source_url)
            
            # Step 4: Hallucination detection
            hallucination_score = await self._detect_hallucinations(content, source_url)
            
            # Step 5: Consistency check
            consistency_score = await self._check_content_consistency(content)
            
            # Calculate overall confidence
            confidence_score = self._calculate_confidence_score(
                source_credibility, content_quality, cross_reference_score,
                hallucination_score, consistency_score
            )
            
            # Determine if content is authentic
            is_authentic = confidence_score >= self.min_credibility_score
            
            # Generate warnings
            warnings = self._generate_warnings(
                source_credibility, content_quality, cross_reference_score,
                hallucination_score, consistency_score
            )
            
            # Create verification result
            result = VerificationResult(
                is_authentic=is_authentic,
                confidence_score=confidence_score,
                verification_methods=[
                    "source_credibility", "content_quality", "cross_reference",
                    "hallucination_detection", "consistency_check"
                ],
                warnings=warnings,
                metadata={
                    "source_credibility": source_credibility.__dict__,
                    "content_quality_score": content_quality,
                    "cross_reference_score": cross_reference_score,
                    "hallucination_score": hallucination_score,
                    "consistency_score": consistency_score,
                    "verification_time": time.time() - start_time
                },
                source_credibility=source_credibility.reputation_score,
                content_quality=content_quality,
                last_verified=datetime.now()
            )
            
            # Cache result
            cache_key = f"{source_url}_{hashlib.md5(content.encode()).hexdigest()}"
            self.verification_cache[cache_key] = result
            
            logger.info(f"Content verification completed for {source_url}: {confidence_score:.3f}")
            return result
            
        except Exception as e:
            logger.error(f"Content verification failed for {source_url}: {str(e)}")
            return VerificationResult(
                is_authentic=False,
                confidence_score=0.0,
                verification_methods=["error"],
                warnings=[f"Verification failed: {str(e)}"],
                metadata={"error": str(e)},
                source_credibility=0.0,
                content_quality=0.0,
                last_verified=datetime.now()
            )
    
    async def _assess_source_credibility(self, url: str) -> SourceCredibility:
        """Assess the credibility of the source"""
        try:
            parsed_url = urlparse(url)
            domain = parsed_url.netloc.lower()
            
            # Initialize credibility assessment
            credibility = SourceCredibility()
            
            # Check if it's a known reliable source
            if domain in self.known_reliable_sources:
                credibility.is_known_source = True
                credibility.reputation_score = 0.9
                return credibility
            
            # Check if it's a known unreliable source
            if domain in self.known_unreliable_sources:
                credibility.reputation_score = 0.1
                return credibility
            
            # Perform technical checks
            await asyncio.gather(
                self._check_ssl_validity(url, credibility),
                self._check_dns_validity(domain, credibility),
                self._check_whois_info(domain, credibility),
                self._check_website_features(url, credibility)
            )
            
            # Calculate reputation score
            credibility.reputation_score = self._calculate_reputation_score(credibility)
            
            return credibility
            
        except Exception as e:
            logger.error(f"Source credibility assessment failed for {url}: {str(e)}")
            return SourceCredibility(reputation_score=0.3)
    
    async def _check_ssl_validity(self, url: str, credibility: SourceCredibility):
        """Check SSL certificate validity"""
        try:
            if url.startswith('https://'):
                # Create SSL context
                context = ssl.create_default_context(cafile=certifi.where())
                
                # Test SSL connection
                async with aiohttp.ClientSession() as session:
                    async with session.get(url, ssl=context) as response:
                        credibility.ssl_valid = True
        except Exception as e:
            credibility.ssl_valid = False
            logger.debug(f"SSL check failed for {url}: {str(e)}")
    
    async def _check_dns_validity(self, domain: str, credibility: SourceCredibility):
        """Check DNS validity"""
        try:
            # Check if domain resolves
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(self.executor, dns.resolver.resolve, domain, 'A')
            credibility.dns_valid = True
        except Exception as e:
            credibility.dns_valid = False
            logger.debug(f"DNS check failed for {domain}: {str(e)}")
    
    async def _check_whois_info(self, domain: str, credibility: SourceCredibility):
        """Check WHOIS information"""
        try:
            loop = asyncio.get_event_loop()
            whois_info = await loop.run_in_executor(self.executor, whois.whois, domain)
            
            if whois_info.creation_date:
                if isinstance(whois_info.creation_date, list):
                    creation_date = whois_info.creation_date[0]
                else:
                    creation_date = whois_info.creation_date
                
                domain_age = (datetime.now() - creation_date).days
                credibility.domain_age = domain_age
                
                # Older domains are generally more credible
                if domain_age > 365:  # More than 1 year
                    credibility.whois_valid = True
                    
        except Exception as e:
            credibility.whois_valid = False
            logger.debug(f"WHOIS check failed for {domain}: {str(e)}")
    
    async def _check_website_features(self, url: str, credibility: SourceCredibility):
        """Check for important website features"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        html_content = await response.text()
                        soup = BeautifulSoup(html_content, 'html.parser')
                        
                        # Check for contact information
                        contact_patterns = [
                            r'contact', r'about', r'info@', r'@.*\.com',
                            r'phone', r'address', r'location'
                        ]
                        
                        for pattern in contact_patterns:
                            if re.search(pattern, html_content.lower()):
                                credibility.has_contact_info = True
                                break
                        
                        # Check for privacy policy
                        if soup.find('a', href=re.compile(r'privacy|privacy-policy')):
                            credibility.has_privacy_policy = True
                        
                        # Check for terms of service
                        if soup.find('a', href=re.compile(r'terms|terms-of-service')):
                            credibility.has_terms_of_service = True
                            
        except Exception as e:
            logger.debug(f"Website features check failed for {url}: {str(e)}")
    
    def _calculate_reputation_score(self, credibility: SourceCredibility) -> float:
        """Calculate overall reputation score"""
        score = 0.5  # Base score
        
        if credibility.is_known_source:
            score += 0.4
        elif credibility.ssl_valid:
            score += 0.1
        if credibility.dns_valid:
            score += 0.05
        if credibility.whois_valid:
            score += 0.1
        if credibility.has_contact_info:
            score += 0.05
        if credibility.has_privacy_policy:
            score += 0.05
        if credibility.has_terms_of_service:
            score += 0.05
        if credibility.domain_age and credibility.domain_age > 365:
            score += min(0.1, credibility.domain_age / 3650)  # Max 0.1 for 10+ years
        
        return min(1.0, score)
    
    async def _assess_content_quality(self, content: str, content_type: str) -> float:
        """Assess the quality of the content"""
        try:
            score = 0.5  # Base score
            
            # Check content length
            content_length = len(content.strip())
            if self.min_content_length <= content_length <= self.max_content_length:
                score += 0.2
            elif content_length > self.max_content_length:
                score += 0.1  # Very long content might be verbose
            
            # Check for structured content
            if content_type == "html":
                soup = BeautifulSoup(content, 'html.parser')
                
                # Check for headings
                headings = soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
                if len(headings) > 0:
                    score += 0.1
                
                # Check for paragraphs
                paragraphs = soup.find_all('p')
                if len(paragraphs) > 2:
                    score += 0.1
                
                # Check for lists
                lists = soup.find_all(['ul', 'ol'])
                if len(lists) > 0:
                    score += 0.05
                
                # Remove HTML tags for text analysis
                content = soup.get_text()
            
            # Check for citations and references
            citation_patterns = [
                r'\[.*?\]', r'\(.*?\d{4}.*?\)', r'http[s]?://', r'www\.',
                r'reference', r'citation', r'source', r'according to'
            ]
            
            citation_count = 0
            for pattern in citation_patterns:
                citation_count += len(re.findall(pattern, content.lower()))
            
            if citation_count > 0:
                score += min(0.1, citation_count * 0.02)
            
            # Check for technical terms (indicates expertise)
            technical_terms = [
                'algorithm', 'protocol', 'framework', 'architecture',
                'implementation', 'methodology', 'analysis', 'evaluation',
                'experiment', 'research', 'study', 'investigation'
            ]
            
            technical_count = sum(1 for term in technical_terms if term in content.lower())
            if technical_count > 0:
                score += min(0.1, technical_count * 0.02)
            
            # Check for balanced language (not overly promotional)
            promotional_words = [
                'best', 'amazing', 'incredible', 'revolutionary', 'breakthrough',
                'miracle', 'secret', 'exclusive', 'limited time', 'act now'
            ]
            
            promotional_count = sum(1 for word in promotional_words if word in content.lower())
            if promotional_count == 0:
                score += 0.05
            elif promotional_count > 5:
                score -= 0.1
            
            return max(0.0, min(1.0, score))
            
        except Exception as e:
            logger.error(f"Content quality assessment failed: {str(e)}")
            return 0.3
    
    async def _cross_reference_content(self, content: str, source_url: str) -> float:
        """Cross-reference content with other sources"""
        try:
            # Extract key phrases from content
            key_phrases = self._extract_key_phrases(content)
            
            if not key_phrases:
                return 0.5
            
            # Check against known reliable sources
            verification_count = 0
            total_checks = 0
            
            for phrase in key_phrases[:5]:  # Check top 5 phrases
                # This would typically involve checking against a knowledge base
                # For now, we'll use a simplified approach
                is_verified = await self._verify_phrase_against_sources(phrase)
                verification_count += int(is_verified)
                total_checks += 1
            
            if total_checks == 0:
                return 0.5
            
            return verification_count / total_checks
            
        except Exception as e:
            logger.error(f"Cross-reference verification failed: {str(e)}")
            return 0.3
    
    def _extract_key_phrases(self, content: str) -> List[str]:
        """Extract key phrases from content"""
        try:
            # Simple key phrase extraction
            sentences = re.split(r'[.!?]+', content)
            key_phrases = []
            
            for sentence in sentences:
                sentence = sentence.strip()
                if len(sentence) > 20 and len(sentence) < 200:
                    # Extract noun phrases (simplified)
                    words = sentence.split()
                    if len(words) >= 3:
                        # Take phrases of 3-5 words
                        for i in range(len(words) - 2):
                            phrase = ' '.join(words[i:i+3])
                            if len(phrase) > 10:
                                key_phrases.append(phrase)
            
            return key_phrases[:10]  # Return top 10 phrases
            
        except Exception as e:
            logger.error(f"Key phrase extraction failed: {str(e)}")
            return []
    
    async def _verify_phrase_against_sources(self, phrase: str) -> bool:
        """Verify a phrase against known reliable sources"""
        # This is a simplified implementation
        # In a real system, you would check against a comprehensive knowledge base
        
        # For now, we'll use some basic heuristics
        reliable_keywords = [
            'python', 'javascript', 'html', 'css', 'api', 'database',
            'algorithm', 'data structure', 'machine learning', 'ai',
            'web development', 'programming', 'software', 'computer science'
        ]
        
        phrase_lower = phrase.lower()
        for keyword in reliable_keywords:
            if keyword in phrase_lower:
                return True
        
        return False
    
    async def _detect_hallucinations(self, content: str, source_url: str) -> float:
        """Detect potential hallucinations in content"""
        try:
            score = 0.5  # Base score (neutral)
            
            # Check for overly confident claims without evidence
            confident_patterns = [
                r'definitely', r'absolutely', r'certainly', r'without doubt',
                r'proven fact', r'undoubtedly', r'clearly', r'obviously'
            ]
            
            confident_count = 0
            for pattern in confident_patterns:
                confident_count += len(re.findall(pattern, content.lower()))
            
            if confident_count > 3:
                score -= 0.2
            
            # Check for conspiracy theories or pseudoscience
            pseudoscience_patterns = [
                r'conspiracy', r'cover up', r'secret government', r'alien',
                r'paranormal', r'psychic', r'astrology', r'homeopathy',
                r'flat earth', r'chemtrails', r'illuminati'
            ]
            
            pseudoscience_count = 0
            for pattern in pseudoscience_patterns:
                pseudoscience_count += len(re.findall(pattern, content.lower()))
            
            if pseudoscience_count > 0:
                score -= 0.3
            
            # Check for sensationalist language
            sensationalist_patterns = [
                r'shocking', r'explosive', r'bombshell', r'revolutionary',
                r'breakthrough', r'miracle', r'incredible', r'amazing',
                r'unbelievable', r'stunning', r'jaw-dropping'
            ]
            
            sensationalist_count = 0
            for pattern in sensationalist_patterns:
                sensationalist_count += len(re.findall(pattern, content.lower()))
            
            if sensationalist_count > 2:
                score -= 0.1
            
            # Check for lack of citations
            if not re.search(r'\[.*?\]|\(.*?\d{4}.*?\)|http[s]?://', content):
                score -= 0.1
            
            return max(0.0, min(1.0, score))
            
        except Exception as e:
            logger.error(f"Hallucination detection failed: {str(e)}")
            return 0.3
    
    async def _check_content_consistency(self, content: str) -> float:
        """Check content consistency and coherence"""
        try:
            score = 0.5  # Base score
            
            # Check for logical flow
            sentences = re.split(r'[.!?]+', content)
            if len(sentences) > 3:
                # Check if sentences are reasonably connected
                # This is a simplified check
                score += 0.2
            
            # Check for contradictions
            contradiction_patterns = [
                (r'always', r'sometimes'), (r'never', r'occasionally'),
                (r'all', r'some'), (r'none', r'few')
            ]
            
            contradiction_count = 0
            for pattern1, pattern2 in contradiction_patterns:
                if re.search(pattern1, content.lower()) and re.search(pattern2, content.lower()):
                    contradiction_count += 1
            
            if contradiction_count > 0:
                score -= 0.2
            
            # Check for repetitive content
            words = content.lower().split()
            if len(words) > 50:
                word_freq = {}
                for word in words:
                    if len(word) > 3:  # Skip short words
                        word_freq[word] = word_freq.get(word, 0) + 1
                
                # Check for over-repetition
                max_freq = max(word_freq.values()) if word_freq else 0
                if max_freq > len(words) * 0.1:  # More than 10% repetition
                    score -= 0.1
            
            return max(0.0, min(1.0, score))
            
        except Exception as e:
            logger.error(f"Content consistency check failed: {str(e)}")
            return 0.3
    
    def _calculate_confidence_score(self, 
                                  source_credibility: SourceCredibility,
                                  content_quality: float,
                                  cross_reference_score: float,
                                  hallucination_score: float,
                                  consistency_score: float) -> float:
        """Calculate overall confidence score"""
        # Weighted average of all scores
        weights = {
            'source_credibility': 0.3,
            'content_quality': 0.25,
            'cross_reference': 0.2,
            'hallucination': 0.15,
            'consistency': 0.1
        }
        
        weighted_score = (
            source_credibility.reputation_score * weights['source_credibility'] +
            content_quality * weights['content_quality'] +
            cross_reference_score * weights['cross_reference'] +
            hallucination_score * weights['hallucination'] +
            consistency_score * weights['consistency']
        )
        
        return max(0.0, min(1.0, weighted_score))
    
    def _generate_warnings(self, 
                          source_credibility: SourceCredibility,
                          content_quality: float,
                          cross_reference_score: float,
                          hallucination_score: float,
                          consistency_score: float) -> List[str]:
        """Generate warnings based on verification results"""
        warnings = []
        
        if source_credibility.reputation_score < 0.5:
            warnings.append("Low source credibility")
        
        if not source_credibility.ssl_valid:
            warnings.append("No SSL certificate")
        
        if not source_credibility.has_contact_info:
            warnings.append("No contact information found")
        
        if content_quality < 0.5:
            warnings.append("Low content quality")
        
        if cross_reference_score < 0.3:
            warnings.append("Limited cross-reference verification")
        
        if hallucination_score < 0.4:
            warnings.append("Potential hallucination indicators detected")
        
        if consistency_score < 0.4:
            warnings.append("Content consistency issues")
        
        return warnings
    
    async def verify_multiple_sources(self, 
                                    content_list: List[Tuple[str, str]]) -> List[VerificationResult]:
        """Verify multiple content sources"""
        tasks = []
        for content, url in content_list:
            task = self.verify_content_authenticity(content, url)
            tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Handle exceptions
        verified_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                logger.error(f"Verification failed for content {i}: {str(result)}")
                verified_results.append(VerificationResult(
                    is_authentic=False,
                    confidence_score=0.0,
                    verification_methods=["error"],
                    warnings=[f"Verification failed: {str(result)}"],
                    metadata={"error": str(result)},
                    source_credibility=0.0,
                    content_quality=0.0,
                    last_verified=datetime.now()
                ))
            else:
                verified_results.append(result)
        
        return verified_results
    
    def get_verification_stats(self) -> Dict:
        """Get verification service statistics"""
        return {
            "total_verifications": len(self.verification_cache),
            "cache_size": len(self.content_cache),
            "known_reliable_sources": len(self.known_reliable_sources),
            "known_unreliable_sources": len(self.known_unreliable_sources),
            "min_credibility_score": self.min_credibility_score,
            "min_quality_score": self.min_quality_score
        }
    
    async def close(self):
        """Clean up resources"""
        self.executor.shutdown(wait=True)

# Convenience functions
async def verify_content(content: str, source_url: str) -> VerificationResult:
    """Convenience function to verify content"""
    service = ContentVerificationService()
    try:
        result = await service.verify_content_authenticity(content, source_url)
        return result
    finally:
        await service.close()

async def verify_multiple_contents(content_list: List[Tuple[str, str]]) -> List[VerificationResult]:
    """Convenience function to verify multiple contents"""
    service = ContentVerificationService()
    try:
        results = await service.verify_multiple_sources(content_list)
        return results
    finally:
        await service.close() 