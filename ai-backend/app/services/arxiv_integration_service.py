"""
ArXiv Integration Service
Domain-agnostic research paper integration and analysis for multiple industries
"""

import asyncio
import aiohttp
import xml.etree.ElementTree as ET
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from datetime import datetime, timedelta
import structlog
from pydantic import BaseModel
import feedparser
import json

logger = structlog.get_logger()

@dataclass
class ArXivPaper:
    id: str
    title: str
    authors: List[str]
    abstract: str
    categories: List[str]
    published_date: datetime
    updated_date: datetime
    pdf_url: str
    summary: Optional[str] = None
    relevance_score: Optional[float] = None
    domain_entities: Optional[List[str]] = None
    domain: Optional[str] = None

class DomainResearchConfig:
    """Domain-specific research configurations"""
    
    def __init__(self):
        self.domain_configs = {
            "healthcare": {
                "categories": [
                    "q-bio.QM", "q-bio.BM", "q-bio.CB", "q-bio.GN", "q-bio.MN",
                    "q-bio.NC", "q-bio.OT", "q-bio.PE", "q-bio.SC", "q-bio.TO",
                    "cs.AI", "cs.LG", "cs.CL", "stat.ML", "stat.ME"
                ],
                "keywords": [
                    "clinical", "medical", "healthcare", "patient", "treatment",
                    "diagnosis", "therapy", "drug", "medication", "surgery",
                    "disease", "symptom", "cancer", "cardiology", "neurology",
                    "oncology", "pediatrics", "emergency", "intensive care"
                ],
                "evidence_levels": {
                    "randomized controlled trial": "Level 1",
                    "systematic review": "Level 1",
                    "meta-analysis": "Level 1",
                    "cohort study": "Level 2",
                    "case-control": "Level 2",
                    "case series": "Level 3",
                    "case report": "Level 3"
                }
            },
            "education": {
                "categories": [
                    "cs.AI", "cs.LG", "cs.CL", "cs.CY", "cs.HC",
                    "stat.ML", "stat.ME", "physics.ed-ph", "math.OC"
                ],
                "keywords": [
                    "education", "learning", "teaching", "pedagogy", "curriculum",
                    "assessment", "student", "teacher", "classroom", "online learning",
                    "educational technology", "adaptive learning", "personalized education"
                ],
                "evidence_levels": {
                    "randomized controlled trial": "Level 1",
                    "quasi-experimental": "Level 2",
                    "longitudinal study": "Level 2",
                    "case study": "Level 3",
                    "survey": "Level 4"
                }
            },
            "agriculture": {
                "categories": [
                    "q-bio.QM", "q-bio.BM", "cs.AI", "cs.LG", "stat.ML",
                    "physics.ao-ph", "physics.geo-ph", "math.OC"
                ],
                "keywords": [
                    "agriculture", "farming", "crop", "soil", "irrigation",
                    "pesticide", "fertilizer", "yield", "precision agriculture",
                    "sustainable farming", "climate", "weather", "harvest"
                ],
                "evidence_levels": {
                    "field trial": "Level 1",
                    "controlled experiment": "Level 2",
                    "observational study": "Level 3",
                    "case study": "Level 4"
                }
            },
            "finance": {
                "categories": [
                    "q-fin.CP", "q-fin.PM", "q-fin.PR", "q-fin.RM", "q-fin.ST",
                    "cs.AI", "cs.LG", "stat.ML", "stat.ME", "math.OC"
                ],
                "keywords": [
                    "finance", "investment", "trading", "risk", "portfolio",
                    "market", "algorithmic trading", "financial modeling",
                    "asset pricing", "derivatives", "banking", "insurance"
                ],
                "evidence_levels": {
                    "empirical study": "Level 1",
                    "backtesting": "Level 2",
                    "simulation": "Level 3",
                    "theoretical": "Level 4"
                }
            }
        }
        
        # Generic research patterns
        self.generic_patterns = {
            "result_indicators": [
                "found", "showed", "demonstrated", "revealed", "indicated",
                "concluded", "suggested", "revealed", "established"
            ],
            "limitation_indicators": [
                "limitation", "constraint", "restriction", "small sample",
                "preliminary", "further study", "more research"
            ],
            "future_indicators": [
                "future work", "next steps", "future research",
                "recommendations", "suggestions", "proposed"
            ]
        }

class ArXivIntegrationService:
    """Domain-agnostic ArXiv research paper integration for multi-industry applications"""
    
    def __init__(self):
        self.base_url = "http://export.arxiv.org/api/query"
        self.domain_config = DomainResearchConfig()
        
        # Cache for recent papers
        self.paper_cache = {}
        self.cache_duration = timedelta(hours=6)
        
        # Active domains
        self.active_domains = set(["healthcare"])  # Start with healthcare
    
    async def search_domain_papers(self, 
                                 query: str, 
                                 domain: str,
                                 max_results: int = 50,
                                 category_filter: Optional[List[str]] = None,
                                 date_filter: Optional[str] = None) -> List[ArXivPaper]:
        """Search for domain-specific research papers on ArXiv"""
        
        try:
            # Validate domain
            if domain not in self.domain_config.domain_configs:
                logger.warning(f"Domain {domain} not configured, using generic search")
                domain = "healthcare"  # Default fallback
            
            # Build search query with domain context
            search_query = self._build_domain_search_query(query, domain, category_filter)
            
            # Construct API URL
            params = {
                "search_query": search_query,
                "start": 0,
                "max_results": max_results,
                "sortBy": "submittedDate",
                "sortOrder": "descending"
            }
            
            if date_filter:
                params["date_filter"] = date_filter
            
            # Make API request
            async with aiohttp.ClientSession() as session:
                async with session.get(self.base_url, params=params) as response:
                    if response.status == 200:
                        xml_data = await response.text()
                        papers = await self._parse_arxiv_response(xml_data)
                        
                        # Filter and score papers for domain
                        filtered_papers = await self._filter_domain_papers(papers, domain)
                        scored_papers = await self._score_paper_relevance(filtered_papers, query, domain)
                        
                        # Add domain information
                        for paper in scored_papers:
                            paper.domain = domain
                        
                        # Cache results
                        cache_key = f"{domain}_{query}_{max_results}_{date_filter}"
                        self.paper_cache[cache_key] = {
                            "papers": scored_papers,
                            "timestamp": datetime.now()
                        }
                        
                        return scored_papers
                    else:
                        logger.error(f"ArXiv API request failed: {response.status}")
                        return []
                        
        except Exception as e:
            logger.error(f"ArXiv search failed: {e}")
            return []
    
    async def get_latest_domain_papers(self, 
                                     domain: str,
                                     category: Optional[str] = None,
                                     days_back: int = 7) -> List[ArXivPaper]:
        """Get latest domain-specific papers from ArXiv"""
        
        try:
            # Validate domain
            if domain not in self.domain_config.domain_configs:
                logger.warning(f"Domain {domain} not configured")
                return []
            
            # Calculate date range
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days_back)
            
            # Build date filter
            date_filter = f"submittedDate:[{start_date.strftime('%Y%m%d')}0000 TO {end_date.strftime('%Y%m%d')}2359]"
            
            # Get domain keywords for search
            domain_config = self.domain_config.domain_configs[domain]
            domain_keywords = " OR ".join(domain_config["keywords"][:5])  # Use top 5 keywords
            
            # Search for recent papers
            papers = await self.search_domain_papers(
                query=domain_keywords,
                domain=domain,
                max_results=100,
                category_filter=[category] if category else None,
                date_filter=date_filter
            )
            
            return papers
            
        except Exception as e:
            logger.error(f"Failed to get latest papers for domain {domain}: {e}")
            return []
    
    async def analyze_paper_content(self, paper: ArXivPaper) -> Dict[str, Any]:
        """Analyze paper content for domain relevance and insights"""
        
        try:
            domain = paper.domain or "healthcare"
            
            analysis = {
                "domain_entities": await self._extract_domain_entities(paper.abstract, domain),
                "domain_relevance": await self._assess_domain_relevance(paper, domain),
                "evidence_level": await self._determine_evidence_level(paper, domain),
                "key_findings": await self._extract_key_findings(paper.abstract),
                "limitations": await self._identify_limitations(paper.abstract),
                "domain_implications": await self._assess_domain_implications(paper, domain)
            }
            
            return analysis
            
        except Exception as e:
            logger.error(f"Paper analysis failed: {e}")
            return {}
    
    async def generate_domain_research_summary(self, papers: List[ArXivPaper], domain: str) -> Dict[str, Any]:
        """Generate comprehensive research summary for specific domain"""
        
        try:
            summary = {
                "domain": domain,
                "total_papers": len(papers),
                "research_trends": await self._identify_domain_trends(papers, domain),
                "key_themes": await self._extract_domain_themes(papers, domain),
                "domain_implications": await self._synthesize_domain_implications(papers, domain),
                "research_gaps": await self._identify_domain_gaps(papers, domain),
                "future_directions": await self._suggest_domain_directions(papers, domain)
            }
            
            return summary
            
        except Exception as e:
            logger.error(f"Domain research summary generation failed: {e}")
            return {}
    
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
    
    async def _build_domain_search_query(self, query: str, domain: str, category_filter: Optional[List[str]] = None) -> str:
        """Build ArXiv search query with domain context"""
        
        domain_config = self.domain_config.domain_configs.get(domain, {})
        domain_keywords = domain_config.get("keywords", [])
        
        # Add domain context to query
        domain_context = " OR ".join(domain_keywords[:3])  # Use top 3 keywords
        base_query = f"all:{query} AND ({domain_context})"
        
        # Add category filter
        if category_filter:
            category_query = " OR ".join([f"cat:{cat}" for cat in category_filter])
            base_query += f" AND ({category_query})"
        else:
            # Use domain-specific categories
            domain_categories = domain_config.get("categories", [])
            if domain_categories:
                category_query = " OR ".join([f"cat:{cat}" for cat in domain_categories[:5]])
                base_query += f" AND ({category_query})"
        
        return base_query
    
    async def _parse_arxiv_response(self, xml_data: str) -> List[ArXivPaper]:
        """Parse ArXiv XML response"""
        
        papers = []
        try:
            root = ET.fromstring(xml_data)
            
            for entry in root.findall(".//{http://www.w3.org/2005/Atom}entry"):
                paper = await self._parse_paper_entry(entry)
                if paper:
                    papers.append(paper)
                    
        except Exception as e:
            logger.error(f"XML parsing failed: {e}")
        
        return papers
    
    async def _parse_paper_entry(self, entry) -> Optional[ArXivPaper]:
        """Parse individual paper entry"""
        
        try:
            # Extract basic information
            paper_id = entry.find(".//{http://www.w3.org/2005/Atom}id").text.split("/")[-1]
            title = entry.find(".//{http://www.w3.org/2005/Atom}title").text.strip()
            abstract = entry.find(".//{http://www.w3.org/2005/Atom}summary").text.strip()
            
            # Extract authors
            authors = []
            for author in entry.findall(".//{http://www.w3.org/2005/Atom}author"):
                name = author.find(".//{http://www.w3.org/2005/Atom}name").text
                authors.append(name)
            
            # Extract categories
            categories = []
            for category in entry.findall(".//{http://arxiv.org/schemas/atom}category"):
                categories.append(category.get("term"))
            
            # Extract dates
            published = entry.find(".//{http://www.w3.org/2005/Atom}published").text
            updated = entry.find(".//{http://www.w3.org/2005/Atom}updated").text
            
            # Extract PDF URL
            pdf_url = None
            for link in entry.findall(".//{http://www.w3.org/2005/Atom}link"):
                if link.get("title") == "pdf":
                    pdf_url = link.get("href")
                    break
            
            return ArXivPaper(
                id=paper_id,
                title=title,
                authors=authors,
                abstract=abstract,
                categories=categories,
                published_date=datetime.fromisoformat(published.replace("Z", "+00:00")),
                updated_date=datetime.fromisoformat(updated.replace("Z", "+00:00")),
                pdf_url=pdf_url
            )
            
        except Exception as e:
            logger.error(f"Paper entry parsing failed: {e}")
            return None
    
    async def _filter_domain_papers(self, papers: List[ArXivPaper], domain: str) -> List[ArXivPaper]:
        """Filter papers for domain relevance"""
        
        if domain not in self.domain_config.domain_configs:
            return papers  # Return all papers if domain not configured
        
        domain_config = self.domain_config.domain_configs[domain]
        domain_papers = []
        
        for paper in papers:
            # Check categories
            has_domain_category = any(cat in domain_config["categories"] for cat in paper.categories)
            
            # Check abstract for domain keywords
            abstract_lower = paper.abstract.lower()
            has_domain_keywords = any(keyword in abstract_lower for keyword in domain_config["keywords"])
            
            if has_domain_category or has_domain_keywords:
                domain_papers.append(paper)
        
        return domain_papers
    
    async def _score_paper_relevance(self, papers: List[ArXivPaper], query: str, domain: str) -> List[ArXivPaper]:
        """Score papers for relevance to query and domain"""
        
        query_words = set(query.lower().split())
        domain_config = self.domain_config.domain_configs.get(domain, {})
        domain_keywords = domain_config.get("keywords", [])
        
        for paper in papers:
            # Calculate relevance score
            title_words = set(paper.title.lower().split())
            abstract_words = set(paper.abstract.lower().split())
            
            # Title relevance (weighted higher)
            title_overlap = len(query_words.intersection(title_words))
            title_score = title_overlap / max(len(title_words), 1) * 0.5
            
            # Abstract relevance
            abstract_overlap = len(query_words.intersection(abstract_words))
            abstract_score = abstract_overlap / max(len(abstract_words), 1) * 0.3
            
            # Domain keyword bonus
            domain_bonus = 0.2 if any(keyword in paper.abstract.lower() 
                                     for keyword in domain_keywords) else 0.0
            
            paper.relevance_score = min(1.0, title_score + abstract_score + domain_bonus)
        
        # Sort by relevance score
        papers.sort(key=lambda x: x.relevance_score or 0.0, reverse=True)
        return papers
    
    async def _extract_domain_entities(self, text: str, domain: str) -> List[str]:
        """Extract domain-specific entities from text"""
        
        if domain not in self.domain_config.domain_configs:
            return []
        
        domain_config = self.domain_config.domain_configs[domain]
        domain_entities = []
        
        text_lower = text.lower()
        for keyword in domain_config["keywords"]:
            if keyword in text_lower:
                domain_entities.append(keyword)
        
        return domain_entities
    
    async def _assess_domain_relevance(self, paper: ArXivPaper, domain: str) -> Dict[str, Any]:
        """Assess domain relevance of paper"""
        
        if domain not in self.domain_config.domain_configs:
            return {"score": 0.5, "level": "medium", "indicators": []}
        
        domain_config = self.domain_config.domain_configs[domain]
        abstract_lower = paper.abstract.lower()
        
        # Count domain keywords
        keyword_matches = sum(1 for keyword in domain_config["keywords"] 
                            if keyword in abstract_lower)
        
        relevance_score = keyword_matches / len(domain_config["keywords"])
        
        return {
            "score": relevance_score,
            "level": "high" if relevance_score > 0.3 else "medium" if relevance_score > 0.1 else "low",
            "indicators": [keyword for keyword in domain_config["keywords"] 
                          if keyword in abstract_lower]
        }
    
    async def _determine_evidence_level(self, paper: ArXivPaper, domain: str) -> str:
        """Determine evidence level of paper for specific domain"""
        
        if domain not in self.domain_config.domain_configs:
            return "Level 4"
        
        domain_config = self.domain_config.domain_configs[domain]
        evidence_levels = domain_config.get("evidence_levels", {})
        abstract_lower = paper.abstract.lower()
        
        for indicator, level in evidence_levels.items():
            if indicator in abstract_lower:
                return level
        
        return "Level 4"  # Default level
    
    async def _extract_key_findings(self, abstract: str) -> List[str]:
        """Extract key findings from abstract"""
        
        findings = []
        result_indicators = self.domain_config.generic_patterns["result_indicators"]
        
        sentences = abstract.split(". ")
        for sentence in sentences:
            if any(indicator in sentence.lower() for indicator in result_indicators):
                findings.append(sentence.strip())
        
        return findings[:3]  # Return top 3 findings
    
    async def _identify_limitations(self, abstract: str) -> List[str]:
        """Identify limitations mentioned in abstract"""
        
        limitations = []
        limitation_indicators = self.domain_config.generic_patterns["limitation_indicators"]
        
        sentences = abstract.split(". ")
        for sentence in sentences:
            if any(indicator in sentence.lower() for indicator in limitation_indicators):
                limitations.append(sentence.strip())
        
        return limitations
    
    async def _assess_domain_implications(self, paper: ArXivPaper, domain: str) -> Dict[str, Any]:
        """Assess domain implications of paper"""
        
        abstract_lower = paper.abstract.lower()
        
        implications = {
            "immediate_impact": "low",
            "domain_applicability": "medium",
            "practice_changes": [],
            "research_needs": []
        }
        
        # Assess immediate impact
        if any(term in abstract_lower for term in ["breakthrough", "novel", "first", "revolutionary"]):
            implications["immediate_impact"] = "high"
        elif any(term in abstract_lower for term in ["improved", "enhanced", "better"]):
            implications["immediate_impact"] = "medium"
        
        # Assess domain applicability
        if any(term in abstract_lower for term in ["practice", "application", "implementation"]):
            implications["domain_applicability"] = "high"
        
        return implications
    
    async def _identify_domain_trends(self, papers: List[ArXivPaper], domain: str) -> List[str]:
        """Identify research trends for specific domain"""
        
        trends = []
        
        # Count common terms
        term_counts = {}
        for paper in papers:
            words = paper.abstract.lower().split()
            for word in words:
                if len(word) > 4:  # Filter short words
                    term_counts[word] = term_counts.get(word, 0) + 1
        
        # Get most common terms
        common_terms = sorted(term_counts.items(), key=lambda x: x[1], reverse=True)[:10]
        
        for term, count in common_terms:
            if count > len(papers) * 0.3:  # Term appears in 30% of papers
                trends.append(f"Increasing focus on {term} in {domain}")
        
        return trends
    
    async def _extract_domain_themes(self, papers: List[ArXivPaper], domain: str) -> List[str]:
        """Extract key themes for specific domain"""
        
        themes = []
        
        # Domain-specific theme indicators
        theme_indicators = {
            "healthcare": {
                "AI in Healthcare": ["artificial intelligence", "machine learning", "deep learning"],
                "Precision Medicine": ["personalized", "precision", "genomic"],
                "Digital Health": ["digital", "telemedicine", "mobile health"],
                "Clinical Decision Support": ["decision support", "clinical decision", "diagnostic"]
            },
            "education": {
                "AI in Education": ["artificial intelligence", "machine learning", "adaptive learning"],
                "Personalized Learning": ["personalized", "individualized", "customized"],
                "Educational Technology": ["educational technology", "edtech", "digital learning"],
                "Assessment": ["assessment", "evaluation", "testing"]
            },
            "agriculture": {
                "Precision Agriculture": ["precision agriculture", "smart farming", "digital farming"],
                "Crop Management": ["crop management", "yield optimization", "soil health"],
                "Climate Smart": ["climate", "weather", "sustainable", "resilient"],
                "Agricultural Technology": ["agricultural technology", "agtech", "automation"]
            },
            "finance": {
                "Algorithmic Trading": ["algorithmic trading", "automated trading", "high-frequency"],
                "Risk Management": ["risk management", "risk assessment", "portfolio optimization"],
                "Financial Technology": ["fintech", "financial technology", "digital finance"],
                "Market Analysis": ["market analysis", "price prediction", "market forecasting"]
            }
        }
        
        domain_themes = theme_indicators.get(domain, {})
        
        for theme, indicators in domain_themes.items():
            theme_count = 0
            for paper in papers:
                if any(indicator in paper.abstract.lower() for indicator in indicators):
                    theme_count += 1
            
            if theme_count > len(papers) * 0.2:  # Theme appears in 20% of papers
                themes.append(theme)
        
        return themes
    
    async def _synthesize_domain_implications(self, papers: List[ArXivPaper], domain: str) -> List[str]:
        """Synthesize domain implications from papers"""
        
        implications = []
        
        # Domain-specific implication terms
        implication_terms = {
            "healthcare": ["treatment", "diagnosis", "prevention", "management", "care"],
            "education": ["learning", "teaching", "assessment", "curriculum", "pedagogy"],
            "agriculture": ["yield", "efficiency", "sustainability", "management", "optimization"],
            "finance": ["return", "risk", "efficiency", "prediction", "optimization"]
        }
        
        terms = implication_terms.get(domain, [])
        
        for term in terms:
            term_papers = [p for p in papers if term in p.abstract.lower()]
            if len(term_papers) > len(papers) * 0.3:
                implications.append(f"Strong evidence for {term} improvements in {domain}")
        
        return implications
    
    async def _identify_domain_gaps(self, papers: List[ArXivPaper], domain: str) -> List[str]:
        """Identify research gaps for specific domain"""
        
        gaps = []
        gap_indicators = self.domain_config.generic_patterns["limitation_indicators"]
        
        for paper in papers:
            for indicator in gap_indicators:
                if indicator in paper.abstract.lower():
                    gaps.append(f"Research gap identified in {domain}: {paper.title}")
                    break
        
        return gaps[:5]  # Return top 5 gaps
    
    async def _suggest_domain_directions(self, papers: List[ArXivPaper], domain: str) -> List[str]:
        """Suggest future research directions for specific domain"""
        
        directions = []
        future_indicators = self.domain_config.generic_patterns["future_indicators"]
        
        for paper in papers:
            for indicator in future_indicators:
                if indicator in paper.abstract.lower():
                    directions.append(f"Future direction in {domain}: {paper.title}")
                    break
        
        return directions[:5]  # Return top 5 directions

# Global instance
arxiv_integration_service = ArXivIntegrationService() 