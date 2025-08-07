"""
WebAgent Service
Domain-agnostic autonomous web research and information gathering for multiple industries
"""

import asyncio
import aiohttp
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime
import structlog
from pydantic import BaseModel
import json
import re
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
import trafilatura
from newspaper import Article
import feedparser

logger = structlog.get_logger()

@dataclass
class WebSearchResult:
    url: str
    title: str
    snippet: str
    source: str
    relevance_score: float
    content_type: str
    domain: Optional[str] = None
    last_updated: Optional[datetime] = None

@dataclass
class WebPageContent:
    url: str
    title: str
    content: str
    metadata: Dict[str, Any]
    extracted_data: Dict[str, Any]
    credibility_score: float
    domain: Optional[str] = None

class DomainWebConfig:
    """Domain-specific web research configurations"""
    
    def __init__(self):
        self.domain_configs = {
            "healthcare": {
                "trusted_sources": [
                    "mayoclinic.org", "webmd.com", "medlineplus.gov", "nih.gov",
                    "who.int", "cdc.gov", "fda.gov", "pubmed.ncbi.nlm.nih.gov",
                    "uptodate.com", "merckmanuals.com", "emedicine.medscape.com"
                ],
                "keywords": [
                    "treatment", "diagnosis", "symptoms", "medication", "drug",
                    "clinical trial", "medical research", "healthcare", "patient"
                ],
                "verification_indicators": [
                    "peer-reviewed", "clinical study", "medical journal",
                    "healthcare provider", "medical professional"
                ]
            },
            "education": {
                "trusted_sources": [
                    "ed.gov", "nces.ed.gov", "unesco.org", "oecd.org",
                    "researchgate.net", "scholar.google.com", "eric.ed.gov",
                    "education.gov", "academic.edu"
                ],
                "keywords": [
                    "education", "learning", "teaching", "pedagogy", "curriculum",
                    "assessment", "student", "teacher", "classroom", "online learning"
                ],
                "verification_indicators": [
                    "peer-reviewed", "educational research", "academic study",
                    "educational institution", "certified educator"
                ]
            },
            "agriculture": {
                "trusted_sources": [
                    "usda.gov", "fao.org", "epa.gov", "extension.org",
                    "agriculture.gov", "farming.gov", "crop.org",
                    "soil.org", "irrigation.org"
                ],
                "keywords": [
                    "agriculture", "farming", "crop", "soil", "irrigation",
                    "pesticide", "fertilizer", "yield", "precision agriculture"
                ],
                "verification_indicators": [
                    "field study", "agricultural research", "extension service",
                    "certified agronomist", "agricultural expert"
                ]
            },
            "finance": {
                "trusted_sources": [
                    "sec.gov", "finra.org", "federalreserve.gov", "bloomberg.com",
                    "reuters.com", "wsj.com", "ft.com", "investing.com",
                    "yahoo.com/finance", "marketwatch.com"
                ],
                "keywords": [
                    "finance", "investment", "trading", "risk", "portfolio",
                    "market", "algorithmic trading", "financial modeling"
                ],
                "verification_indicators": [
                    "financial analysis", "market research", "regulatory compliance",
                    "certified financial advisor", "licensed professional"
                ]
            }
        }
        
        # Generic patterns for all domains
        self.generic_patterns = {
            "harmful_content": [
                r"\b(hate|violence|threat|kill|harm)\b",
                r"\b(discrimination|racism|sexism)\b",
                r"\b(illegal|criminal|fraud)\b"
            ],
            "credibility_indicators": [
                "peer-reviewed", "research", "study", "analysis",
                "expert", "professional", "certified", "licensed"
            ]
        }

class WebAgentService:
    """Domain-agnostic autonomous web research agent for multi-industry applications"""
    
    def __init__(self):
        self.domain_config = DomainWebConfig()
        
        # Search engines configuration
        self.search_engines = {
            "google": "https://www.google.com/search",
            "bing": "https://www.bing.com/search",
            "duckduckgo": "https://duckduckgo.com/"
        }
        
        # Content extraction settings
        self.max_content_length = 10000
        self.min_content_length = 100
        
        # Credibility scoring weights
        self.credibility_weights = {
            "source_reputation": 0.4,
            "content_quality": 0.3,
            "recency": 0.2,
            "citations": 0.1
        }
        
        # Active domains
        self.active_domains = set(["healthcare"])  # Start with healthcare
    
    async def autonomous_web_research(self, 
                                    query: str,
                                    domain: str,
                                    max_results: int = 10,
                                    content_types: Optional[List[str]] = None,
                                    time_filter: Optional[str] = None) -> Dict[str, Any]:
        """Perform autonomous web research on domain-specific topics"""
        
        try:
            # Validate domain
            if domain not in self.domain_config.domain_configs:
                logger.warning(f"Domain {domain} not configured, using generic search")
                domain = "healthcare"  # Default fallback
            
            # Step 1: Multi-source search with domain context
            search_results = await self._multi_source_search(query, domain, max_results, time_filter)
            
            # Step 2: Content extraction and analysis
            web_contents = await self._extract_and_analyze_content(search_results, domain)
            
            # Step 3: Information synthesis
            synthesis = await self._synthesize_information(web_contents, query, domain)
            
            # Step 4: Credibility assessment
            credibility_assessment = await self._assess_credibility(web_contents, domain)
            
            # Step 5: Generate research report
            research_report = await self._generate_research_report(
                synthesis, credibility_assessment, query, domain
            )
            
            return {
                "query": query,
                "domain": domain,
                "search_results": search_results,
                "web_contents": web_contents,
                "synthesis": synthesis,
                "credibility_assessment": credibility_assessment,
                "research_report": research_report,
                "timestamp": datetime.now()
            }
            
        except Exception as e:
            logger.error(f"Autonomous web research failed: {e}")
            return {"error": str(e)}
    
    async def verify_domain_information(self, 
                                      claim: str,
                                      domain: str,
                                      context: Optional[str] = None) -> Dict[str, Any]:
        """Verify domain-specific claims against authoritative sources"""
        
        try:
            # Validate domain
            if domain not in self.domain_config.domain_configs:
                logger.warning(f"Domain {domain} not configured")
                return {"error": f"Domain {domain} not configured"}
            
            # Step 1: Extract key domain entities
            entities = await self._extract_domain_entities(claim, domain)
            
            # Step 2: Search for verification sources
            verification_sources = await self._search_verification_sources(claim, entities, domain)
            
            # Step 3: Cross-reference information
            cross_references = await self._cross_reference_information(verification_sources, domain)
            
            # Step 4: Assess verification confidence
            verification_confidence = await self._assess_verification_confidence(cross_references, domain)
            
            # Step 5: Generate verification report
            verification_report = await self._generate_verification_report(
                claim, cross_references, verification_confidence, domain
            )
            
            return {
                "claim": claim,
                "domain": domain,
                "verification_sources": verification_sources,
                "cross_references": cross_references,
                "verification_confidence": verification_confidence,
                "verification_report": verification_report,
                "verified": verification_confidence["overall_confidence"] > 0.7
            }
            
        except Exception as e:
            logger.error(f"Domain information verification failed: {e}")
            return {"error": str(e)}
    
    async def monitor_domain_news(self, 
                                domain: str,
                                topics: List[str],
                                sources: Optional[List[str]] = None) -> Dict[str, Any]:
        """Monitor domain-specific news and developments"""
        
        try:
            # Validate domain
            if domain not in self.domain_config.domain_configs:
                logger.warning(f"Domain {domain} not configured")
                return {"error": f"Domain {domain} not configured"}
            
            # Step 1: Collect news from domain-specific sources
            domain_sources = sources or self.domain_config.domain_configs[domain]["trusted_sources"]
            news_items = await self._collect_domain_news(domain, topics, domain_sources)
            
            # Step 2: Analyze news relevance and impact
            news_analysis = await self._analyze_news_relevance(news_items, topics, domain)
            
            # Step 3: Identify trends and patterns
            trends = await self._identify_domain_news_trends(news_items, domain)
            
            # Step 4: Generate news summary
            news_summary = await self._generate_domain_news_summary(news_analysis, trends, domain)
            
            return {
                "domain": domain,
                "topics": topics,
                "news_items": news_items,
                "news_analysis": news_analysis,
                "trends": trends,
                "news_summary": news_summary,
                "timestamp": datetime.now()
            }
            
        except Exception as e:
            logger.error(f"Domain news monitoring failed: {e}")
            return {"error": str(e)}
    
    async def add_domain(self, domain: str, config: Dict[str, Any]) -> bool:
        """Add a new domain configuration"""
        
        try:
            self.domain_config.domain_configs[domain] = config
            self.active_domains.add(domain)
            logger.info(f"Added domain configuration for {domain}")
            return True
        except Exception as e:
            logger.error(f"Failed to add domain {domain}: {e}")
            return False
    
    async def remove_domain(self, domain: str) -> bool:
        """Remove a domain configuration"""
        
        try:
            if domain in self.domain_config.domain_configs:
                del self.domain_config.domain_configs[domain]
            self.active_domains.discard(domain)
            logger.info(f"Removed domain configuration for {domain}")
            return True
        except Exception as e:
            logger.error(f"Failed to remove domain {domain}: {e}")
            return False
    
    def get_active_domains(self) -> List[str]:
        """Get list of active domains"""
        return list(self.active_domains)
    
    async def _multi_source_search(self, 
                                 query: str, 
                                 domain: str,
                                 max_results: int,
                                 time_filter: Optional[str] = None) -> List[WebSearchResult]:
        """Search multiple sources for domain-specific information"""
        
        search_results = []
        
        # Search Google (simulated - in production would use Google Custom Search API)
        google_results = await self._search_google(query, domain, max_results // 2, time_filter)
        search_results.extend(google_results)
        
        # Search domain-specific databases
        domain_results = await self._search_domain_databases(query, domain, max_results // 2)
        search_results.extend(domain_results)
        
        # Remove duplicates and sort by relevance
        unique_results = self._remove_duplicate_results(search_results)
        sorted_results = sorted(unique_results, key=lambda x: x.relevance_score, reverse=True)
        
        return sorted_results[:max_results]
    
    async def _search_google(self, query: str, domain: str, max_results: int, time_filter: Optional[str] = None) -> List[WebSearchResult]:
        """Search Google for domain-specific information"""
        
        # Simulated Google search results with domain context
        domain_config = self.domain_config.domain_configs.get(domain, {})
        domain_keywords = domain_config.get("keywords", [])
        
        mock_results = [
            WebSearchResult(
                url=f"https://www.{domain}-example.com/research/{query.replace(' ', '-')}",
                title=f"{domain.title()} Research: {query}",
                snippet=f"Latest {domain} research findings on {query}...",
                source=f"{domain}-example.com",
                relevance_score=0.95,
                content_type="research_article",
                domain=domain
            )
        ]
        
        return mock_results[:max_results]
    
    async def _search_domain_databases(self, query: str, domain: str, max_results: int) -> List[WebSearchResult]:
        """Search domain-specific databases for authoritative information"""
        
        # Simulated domain database search
        mock_results = [
            WebSearchResult(
                url=f"https://{domain}-database.org/search?q={query}",
                title=f"{domain.title()} Database Results: {query}",
                snippet=f"Authoritative {domain} information from trusted sources...",
                source=f"{domain}-database.org",
                relevance_score=0.98,
                content_type="database_result",
                domain=domain
            )
        ]
        
        return mock_results[:max_results]
    
    async def _extract_and_analyze_content(self, search_results: List[WebSearchResult], domain: str) -> List[WebPageContent]:
        """Extract and analyze content from search results with domain context"""
        
        web_contents = []
        
        for result in search_results:
            try:
                # Extract content from URL (simulated for demo)
                content = await self._extract_webpage_content_mock(result.url, domain)
                
                if content:
                    # Analyze content with domain context
                    analysis = await self._analyze_content_quality(content, domain)
                    
                    # Create WebPageContent object
                    web_content = WebPageContent(
                        url=result.url,
                        title=content.get("title", result.title),
                        content=content.get("text", ""),
                        metadata=content.get("metadata", {}),
                        extracted_data=analysis,
                        credibility_score=analysis.get("credibility_score", 0.5),
                        domain=domain
                    )
                    
                    web_contents.append(web_content)
                    
            except Exception as e:
                logger.error(f"Content extraction failed for {result.url}: {e}")
                continue
        
        return web_contents
    
    async def _extract_webpage_content_mock(self, url: str, domain: str) -> Optional[Dict[str, Any]]:
        """Mock webpage content extraction for demo purposes"""
        
        # Simulated content extraction
        domain_config = self.domain_config.domain_configs.get(domain, {})
        domain_keywords = domain_config.get("keywords", [])
        
        mock_content = f"This is comprehensive {domain} content discussing {' and '.join(domain_keywords[:3])}. " \
                      f"The research shows significant advances in {domain} applications. " \
                      f"Expert analysis indicates promising developments in this field."
        
        return {
            "text": mock_content,
            "title": f"{domain.title()} Research Article",
            "metadata": {
                "author": f"{domain.title()} Expert",
                "date": datetime.now().isoformat(),
                "description": f"Comprehensive {domain} research and analysis",
                "language": "en",
                "url": url
            }
        }
    
    async def _analyze_content_quality(self, content: Dict[str, Any], domain: str) -> Dict[str, Any]:
        """Analyze content quality and credibility with domain context"""
        
        text = content.get("text", "")
        metadata = content.get("metadata", {})
        
        # Calculate content quality metrics
        word_count = len(text.split())
        sentence_count = len(text.split('.'))
        avg_sentence_length = word_count / max(sentence_count, 1)
        
        # Check for domain terminology
        domain_config = self.domain_config.domain_configs.get(domain, {})
        domain_terms = sum(1 for keyword in domain_config.get("keywords", []) 
                          if keyword in text.lower())
        domain_density = domain_terms / max(word_count, 1)
        
        # Assess source credibility
        source_credibility = self._assess_source_credibility(metadata.get("url", ""), domain)
        
        # Calculate overall credibility score
        credibility_score = (
            source_credibility * self.credibility_weights["source_reputation"] +
            min(domain_density * 10, 1.0) * self.credibility_weights["content_quality"] +
            0.8 * self.credibility_weights["recency"] +  # Assume recent content
            0.7 * self.credibility_weights["citations"]  # Assume some citations
        )
        
        return {
            "word_count": word_count,
            "sentence_count": sentence_count,
            "avg_sentence_length": avg_sentence_length,
            "domain_terms": domain_terms,
            "domain_density": domain_density,
            "source_credibility": source_credibility,
            "credibility_score": min(credibility_score, 1.0),
            "content_quality": "high" if credibility_score > 0.7 else "medium" if credibility_score > 0.4 else "low"
        }
    
    async def _synthesize_information(self, web_contents: List[WebPageContent], query: str, domain: str) -> Dict[str, Any]:
        """Synthesize information from multiple sources with domain context"""
        
        if not web_contents:
            return {"error": "No content available for synthesis"}
        
        # Extract key information
        key_points = []
        conflicting_info = []
        consensus_points = []
        
        # Analyze content for key points
        for content in web_contents:
            key_points.extend(await self._extract_key_points(content.content, domain))
        
        # Identify consensus and conflicts
        consensus_points, conflicting_info = await self._identify_consensus_and_conflicts(web_contents, domain)
        
        return {
            "key_points": key_points[:10],  # Top 10 key points
            "consensus_points": consensus_points,
            "conflicting_info": conflicting_info,
            "sources_analyzed": len(web_contents),
            "synthesis_confidence": self._calculate_synthesis_confidence(web_contents, domain)
        }
    
    async def _assess_credibility(self, web_contents: List[WebPageContent], domain: str) -> Dict[str, Any]:
        """Assess overall credibility of research results with domain context"""
        
        if not web_contents:
            return {"overall_credibility": 0.0, "assessment": "No content available"}
        
        # Calculate average credibility
        avg_credibility = sum(content.credibility_score for content in web_contents) / len(web_contents)
        
        # Assess source diversity
        sources = set(content.url for content in web_contents)
        source_diversity = len(sources) / len(web_contents)
        
        # Assess content consistency
        consistency_score = await self._assess_content_consistency(web_contents, domain)
        
        return {
            "overall_credibility": avg_credibility,
            "source_diversity": source_diversity,
            "content_consistency": consistency_score,
            "trusted_sources_ratio": self._calculate_trusted_sources_ratio(web_contents, domain),
            "assessment": self._get_credibility_assessment(avg_credibility)
        }
    
    async def _generate_research_report(self, 
                                      synthesis: Dict[str, Any], 
                                      credibility: Dict[str, Any],
                                      query: str,
                                      domain: str) -> Dict[str, Any]:
        """Generate comprehensive research report with domain context"""
        
        return {
            "query": query,
            "domain": domain,
            "executive_summary": await self._generate_executive_summary(synthesis, credibility, domain),
            "key_findings": synthesis.get("key_points", []),
            "consensus_points": synthesis.get("consensus_points", []),
            "conflicting_information": synthesis.get("conflicting_info", []),
            "credibility_assessment": credibility,
            "recommendations": await self._generate_recommendations(synthesis, credibility, domain),
            "sources": synthesis.get("sources_analyzed", 0),
            "confidence_level": synthesis.get("synthesis_confidence", 0.0)
        }
    
    # Helper methods for domain-specific processing
    async def _extract_domain_entities(self, claim: str, domain: str) -> List[str]:
        """Extract domain-specific entities from claim"""
        
        if domain not in self.domain_config.domain_configs:
            return []
        
        domain_config = self.domain_config.domain_configs[domain]
        entities = []
        claim_lower = claim.lower()
        
        for keyword in domain_config.get("keywords", []):
            if keyword in claim_lower:
                entities.append(keyword)
        
        return entities
    
    async def _search_verification_sources(self, claim: str, entities: List[str], domain: str) -> List[WebSearchResult]:
        """Search for verification sources with domain context"""
        
        # Search for verification sources using entities and domain
        search_query = " ".join(entities) + " " + claim[:50] + " " + domain
        return await self._multi_source_search(search_query, domain, max_results=5)
    
    async def _cross_reference_information(self, verification_sources: List[WebSearchResult], domain: str) -> Dict[str, Any]:
        """Cross-reference information from multiple sources with domain context"""
        
        # Simulate cross-referencing with domain context
        return {
            "supporting_sources": len(verification_sources),
            "contradicting_sources": 0,
            "neutral_sources": 0,
            "verification_score": 0.8,
            "domain_specific_verification": True
        }
    
    async def _assess_verification_confidence(self, cross_references: Dict[str, Any], domain: str) -> Dict[str, Any]:
        """Assess verification confidence with domain context"""
        
        verification_score = cross_references.get("verification_score", 0.0)
        
        return {
            "overall_confidence": verification_score,
            "confidence_level": "high" if verification_score > 0.7 else "medium" if verification_score > 0.4 else "low",
            "verification_status": "verified" if verification_score > 0.7 else "partially_verified" if verification_score > 0.4 else "unverified",
            "domain_specific": True
        }
    
    async def _generate_verification_report(self, 
                                          claim: str, 
                                          cross_references: Dict[str, Any],
                                          confidence: Dict[str, Any],
                                          domain: str) -> Dict[str, Any]:
        """Generate verification report with domain context"""
        
        return {
            "claim": claim,
            "domain": domain,
            "verification_status": confidence.get("verification_status", "unknown"),
            "confidence_level": confidence.get("confidence_level", "unknown"),
            "supporting_evidence": cross_references.get("supporting_sources", 0),
            "contradicting_evidence": cross_references.get("contradicting_sources", 0),
            "recommendation": self._get_verification_recommendation(confidence.get("overall_confidence", 0.0))
        }
    
    async def _collect_domain_news(self, domain: str, topics: List[str], sources: List[str]) -> List[Dict[str, Any]]:
        """Collect domain-specific news from various sources"""
        
        # Simulate news collection with domain context
        news_items = []
        
        for topic in topics:
            for source in sources[:3]:  # Limit to top 3 sources
                news_items.append({
                    "title": f"Latest {domain} {topic} developments",
                    "source": source,
                    "topic": topic,
                    "domain": domain,
                    "date": datetime.now(),
                    "url": f"https://{source}/news/{domain}/{topic}",
                    "summary": f"Recent developments in {domain} {topic} research and applications"
                })
        
        return news_items
    
    async def _analyze_news_relevance(self, news_items: List[Dict[str, Any]], topics: List[str], domain: str) -> Dict[str, Any]:
        """Analyze news relevance to topics with domain context"""
        
        relevance_scores = {}
        
        for topic in topics:
            topic_news = [item for item in news_items if item["topic"] == topic]
            relevance_scores[topic] = len(topic_news) / len(news_items) if news_items else 0.0
        
        return {
            "topic_relevance": relevance_scores,
            "overall_relevance": sum(relevance_scores.values()) / len(relevance_scores) if relevance_scores else 0.0,
            "domain_specific": True
        }
    
    async def _identify_domain_news_trends(self, news_items: List[Dict[str, Any]], domain: str) -> List[str]:
        """Identify trends in domain-specific news"""
        
        # Simple trend identification with domain context
        trends = []
        
        if len(news_items) > 5:
            trends.append(f"High volume of {domain} news")
        
        if any("breakthrough" in item["title"].lower() for item in news_items):
            trends.append(f"Breakthrough discoveries in {domain}")
        
        if any("research" in item["title"].lower() for item in news_items):
            trends.append(f"Research developments in {domain}")
        
        return trends
    
    async def _generate_domain_news_summary(self, 
                                          news_analysis: Dict[str, Any], 
                                          trends: List[str],
                                          domain: str) -> Dict[str, Any]:
        """Generate news summary with domain context"""
        
        return {
            "summary": f"Analysis of {len(trends)} key trends in {domain} news",
            "trends": trends,
            "relevance_score": news_analysis.get("overall_relevance", 0.0),
            "key_insights": trends[:3],  # Top 3 insights
            "domain": domain
        }
    
    # Utility methods
    def _remove_duplicate_results(self, results: List[WebSearchResult]) -> List[WebSearchResult]:
        """Remove duplicate search results"""
        
        seen_urls = set()
        unique_results = []
        
        for result in results:
            if result.url not in seen_urls:
                seen_urls.add(result.url)
                unique_results.append(result)
        
        return unique_results
    
    def _assess_source_credibility(self, url: str, domain: str) -> float:
        """Assess credibility of source URL with domain context"""
        
        parsed_domain = urlparse(url).netloc.lower()
        
        # Check if it's a trusted domain source
        domain_config = self.domain_config.domain_configs.get(domain, {})
        trusted_sources = domain_config.get("trusted_sources", [])
        
        for trusted_source in trusted_sources:
            if trusted_source in parsed_domain:
                return 0.9
        
        # Check for educational/academic domains
        if any(edu in parsed_domain for edu in [".edu", ".ac.", "university", "college"]):
            return 0.8
        
        # Check for government domains
        if any(gov in parsed_domain for gov in [".gov", ".org"]):
            return 0.7
        
        # Default credibility for other sources
        return 0.5
    
    async def _extract_key_points(self, content: str, domain: str) -> List[str]:
        """Extract key points from content with domain context"""
        
        # Simple key point extraction
        sentences = content.split('. ')
        key_points = []
        
        # Look for sentences with domain keywords
        domain_config = self.domain_config.domain_configs.get(domain, {})
        domain_keywords = domain_config.get("keywords", [])
        
        for sentence in sentences:
            if any(keyword in sentence.lower() for keyword in domain_keywords):
                if len(sentence) > 20:  # Filter short sentences
                    key_points.append(sentence.strip())
        
        return key_points[:5]  # Return top 5 key points
    
    async def _identify_consensus_and_conflicts(self, web_contents: List[WebPageContent], domain: str) -> Tuple[List[str], List[str]]:
        """Identify consensus and conflicting information with domain context"""
        
        # Simple consensus detection with domain context
        consensus_points = []
        conflicting_info = []
        
        # For now, return basic analysis
        consensus_points.append(f"Multiple sources agree on basic {domain} principles")
        
        return consensus_points, conflicting_info
    
    def _calculate_synthesis_confidence(self, web_contents: List[WebPageContent], domain: str) -> float:
        """Calculate confidence in synthesis with domain context"""
        
        if not web_contents:
            return 0.0
        
        # Average credibility score
        avg_credibility = sum(content.credibility_score for content in web_contents) / len(web_contents)
        
        # Source diversity bonus
        source_diversity = len(set(content.url for content in web_contents)) / len(web_contents)
        
        return min(1.0, avg_credibility * 0.7 + source_diversity * 0.3)
    
    async def _assess_content_consistency(self, web_contents: List[WebPageContent], domain: str) -> float:
        """Assess consistency across content sources with domain context"""
        
        # Simple consistency assessment with domain context
        if len(web_contents) < 2:
            return 1.0
        
        # Check for common domain terms across sources
        domain_config = self.domain_config.domain_configs.get(domain, {})
        domain_keywords = domain_config.get("keywords", [])
        
        all_content = " ".join([content.content.lower() for content in web_contents])
        common_terms = sum(1 for keyword in domain_keywords if keyword in all_content)
        
        return min(1.0, common_terms / len(domain_keywords))
    
    def _calculate_trusted_sources_ratio(self, web_contents: List[WebPageContent], domain: str) -> float:
        """Calculate ratio of trusted sources with domain context"""
        
        if not web_contents:
            return 0.0
        
        trusted_count = 0
        for content in web_contents:
            if self._assess_source_credibility(content.url, domain) > 0.7:
                trusted_count += 1
        
        return trusted_count / len(web_contents)
    
    def _get_credibility_assessment(self, credibility_score: float) -> str:
        """Get credibility assessment string"""
        
        if credibility_score > 0.8:
            return "Highly credible"
        elif credibility_score > 0.6:
            return "Moderately credible"
        elif credibility_score > 0.4:
            return "Somewhat credible"
        else:
            return "Low credibility"
    
    async def _generate_executive_summary(self, synthesis: Dict[str, Any], credibility: Dict[str, Any], domain: str) -> str:
        """Generate executive summary with domain context"""
        
        return f"Research analysis of {synthesis.get('sources_analyzed', 0)} sources in {domain} with {credibility.get('overall_credibility', 0.0):.1%} credibility"
    
    async def _generate_recommendations(self, synthesis: Dict[str, Any], credibility: Dict[str, Any], domain: str) -> List[str]:
        """Generate recommendations with domain context"""
        
        recommendations = []
        
        if credibility.get("overall_credibility", 0.0) < 0.6:
            recommendations.append(f"Verify {domain} information from additional sources")
        
        if synthesis.get("sources_analyzed", 0) < 5:
            recommendations.append(f"Expand {domain} research to include more sources")
        
        return recommendations
    
    def _get_verification_recommendation(self, confidence: float) -> str:
        """Get verification recommendation based on confidence level"""
        
        if confidence > 0.8:
            return "Information appears to be verified"
        elif confidence > 0.6:
            return "Information is likely accurate but verify with additional sources"
        else:
            return "Information requires further verification"

# Global instance
webagent_service = WebAgentService() 