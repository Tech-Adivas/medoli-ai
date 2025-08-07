"""
Advanced Ecosystem API Routes
Domain-agnostic API endpoints for AI Guardrails, ArXiv Integration, and WebAgent services
"""

from fastapi import APIRouter, HTTPException, Depends, Query, Body
from typing import Dict, List, Any, Optional
from pydantic import BaseModel, Field
from datetime import datetime
import structlog

from app.services.ai_guardrails_service import ai_guardrails_service, SafetyLevel, DomainType, ContentType
from app.services.arxiv_integration_service import arxiv_integration_service
from app.services.webagent_service import webagent_service
from app.core.auth import get_current_user, get_user_permissions
from app.core.permissions import Permission, require_auth

logger = structlog.get_logger()

router = APIRouter(prefix="/api/advanced-ecosystem", tags=["Advanced Ecosystem"])

# ============================================================================
# Pydantic Models
# ============================================================================

class SafetyCheckRequest(BaseModel):
    content: str = Field(..., description="Content to validate")
    user_role: str = Field(..., description="User role")
    domain: str = Field(..., description="Domain type")
    content_type: str = Field(..., description="Content type")
    context: Optional[Dict[str, Any]] = Field(None, description="Additional context")

class SafetyCheckResponse(BaseModel):
    passed: bool
    confidence: float
    violations: List[str]
    recommendations: List[str]
    risk_score: float
    domain_specific_checks: Dict[str, Any]

class ArXivSearchRequest(BaseModel):
    query: str = Field(..., description="Search query")
    domain: str = Field(..., description="Domain type")
    max_results: int = Field(50, description="Maximum results")
    category_filter: Optional[List[str]] = Field(None, description="Category filters")
    date_filter: Optional[str] = Field(None, description="Date filter")

class WebResearchRequest(BaseModel):
    query: str = Field(..., description="Research query")
    domain: str = Field(..., description="Domain type")
    max_results: int = Field(10, description="Maximum results")
    content_types: Optional[List[str]] = Field(None, description="Content types")
    time_filter: Optional[str] = Field(None, description="Time filter")

class DomainConfigRequest(BaseModel):
    domain: str = Field(..., description="Domain name")
    config: Dict[str, Any] = Field(..., description="Domain configuration")

# ============================================================================
# AI Guardrails Endpoints
# ============================================================================

@router.post("/guardrails/validate/input", response_model=SafetyCheckResponse)
@require_auth([Permission.AI_CONSULTATION])
async def validate_input_content(
    request: SafetyCheckRequest,
    user = Depends(get_current_user),
    permissions = Depends(get_user_permissions)
):
    """
    Validate input content with AI safety guardrails
    
    **Features:**
    - Domain-specific safety validation
    - HIPAA/GDPR compliance checking
    - Professional boundary validation
    - Emergency situation detection
    - Multi-industry support
    """
    try:
        # Convert string enums to proper types
        domain_type = DomainType(request.domain.lower())
        content_type = ContentType(request.content_type.lower())
        
        # Perform safety validation
        safety_check = await ai_guardrails_service.validate_input(
            content=request.content,
            user_role=request.user_role,
            domain=domain_type,
            content_type=content_type,
            context=request.context
        )
        
        return SafetyCheckResponse(
            passed=safety_check.passed,
            confidence=safety_check.confidence,
            violations=safety_check.violations,
            recommendations=safety_check.recommendations,
            risk_score=safety_check.risk_score,
            domain_specific_checks=safety_check.domain_specific_checks
        )
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Invalid domain or content type: {str(e)}")
    except Exception as e:
        logger.error(f"Input validation failed: {e}")
        raise HTTPException(status_code=500, detail="Input validation failed")

@router.post("/guardrails/validate/output", response_model=SafetyCheckResponse)
@require_auth([Permission.AI_CONSULTATION])
async def validate_output_content(
    response_content: str = Body(..., description="AI response to validate"),
    original_query: str = Body(..., description="Original user query"),
    user_role: str = Body(..., description="User role"),
    domain: str = Body(..., description="Domain type"),
    content_type: str = Body(..., description="Content type"),
    user = Depends(get_current_user),
    permissions = Depends(get_user_permissions)
):
    """
    Validate AI-generated responses for safety and accuracy
    
    **Features:**
    - Hallucination detection
    - Domain-specific accuracy validation
    - Disclaimer validation
    - Professional tone checking
    - Response consistency analysis
    """
    try:
        # Convert string enums to proper types
        domain_type = DomainType(domain.lower())
        content_type_enum = ContentType(content_type.lower())
        
        # Perform output validation
        safety_check = await ai_guardrails_service.validate_output(
            response=response_content,
            original_query=original_query,
            user_role=user_role,
            domain=domain_type,
            content_type=content_type_enum
        )
        
        return SafetyCheckResponse(
            passed=safety_check.passed,
            confidence=safety_check.confidence,
            violations=safety_check.violations,
            recommendations=safety_check.recommendations,
            risk_score=safety_check.risk_score,
            domain_specific_checks=safety_check.domain_specific_checks
        )
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Invalid domain or content type: {str(e)}")
    except Exception as e:
        logger.error(f"Output validation failed: {e}")
        raise HTTPException(status_code=500, detail="Output validation failed")

@router.get("/guardrails/domains")
@require_auth([Permission.VIEW_SYSTEM_INFO])
async def get_active_guardrail_domains(
    user = Depends(get_current_user),
    permissions = Depends(get_user_permissions)
):
    """Get list of active guardrail domains"""
    try:
        domains = ai_guardrails_service.get_active_domains()
        return {"active_domains": domains}
    except Exception as e:
        logger.error(f"Failed to get guardrail domains: {e}")
        raise HTTPException(status_code=500, detail="Failed to get domains")

@router.post("/guardrails/domains")
@require_auth([Permission.ADMIN_ACCESS])
async def add_guardrail_domain(
    request: DomainConfigRequest,
    user = Depends(get_current_user),
    permissions = Depends(get_user_permissions)
):
    """Add a new guardrail domain configuration"""
    try:
        domain_type = DomainType(request.domain.lower())
        success = await ai_guardrails_service.add_domain(domain_type, request.config)
        
        if success:
            return {"message": f"Domain {request.domain} added successfully"}
        else:
            raise HTTPException(status_code=400, detail="Failed to add domain")
            
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Invalid domain: {str(e)}")
    except Exception as e:
        logger.error(f"Failed to add guardrail domain: {e}")
        raise HTTPException(status_code=500, detail="Failed to add domain")

# ============================================================================
# ArXiv Integration Endpoints
# ============================================================================

@router.post("/arxiv/search")
@require_auth([Permission.VIEW_AI_ANALYSIS])
async def search_arxiv_papers(
    request: ArXivSearchRequest,
    user = Depends(get_current_user),
    permissions = Depends(get_user_permissions)
):
    """
    Search ArXiv for domain-specific research papers
    
    **Features:**
    - Domain-specific paper filtering
    - Multi-industry support (Healthcare, Education, Agriculture, Finance)
    - Evidence level assessment
    - Relevance scoring
    - Research trend analysis
    """
    try:
        papers = await arxiv_integration_service.search_domain_papers(
            query=request.query,
            domain=request.domain,
            max_results=request.max_results,
            category_filter=request.category_filter,
            date_filter=request.date_filter
        )
        
        return {
            "query": request.query,
            "domain": request.domain,
            "total_papers": len(papers),
            "papers": [
                {
                    "id": paper.id,
                    "title": paper.title,
                    "authors": paper.authors,
                    "abstract": paper.abstract[:500] + "..." if len(paper.abstract) > 500 else paper.abstract,
                    "categories": paper.categories,
                    "published_date": paper.published_date.isoformat(),
                    "pdf_url": paper.pdf_url,
                    "relevance_score": paper.relevance_score,
                    "domain": paper.domain
                }
                for paper in papers
            ]
        }
        
    except Exception as e:
        logger.error(f"ArXiv search failed: {e}")
        raise HTTPException(status_code=500, detail="ArXiv search failed")

@router.get("/arxiv/latest/{domain}")
@require_auth([Permission.VIEW_AI_ANALYSIS])
async def get_latest_domain_papers(
    domain: str,
    days_back: int = Query(7, description="Days to look back"),
    category: Optional[str] = Query(None, description="Specific category filter"),
    user = Depends(get_current_user),
    permissions = Depends(get_user_permissions)
):
    """Get latest papers for a specific domain"""
    try:
        papers = await arxiv_integration_service.get_latest_domain_papers(
            domain=domain,
            category=category,
            days_back=days_back
        )
        
        return {
            "domain": domain,
            "days_back": days_back,
            "total_papers": len(papers),
            "papers": [
                {
                    "id": paper.id,
                    "title": paper.title,
                    "authors": paper.authors,
                    "published_date": paper.published_date.isoformat(),
                    "relevance_score": paper.relevance_score,
                    "pdf_url": paper.pdf_url
                }
                for paper in papers
            ]
        }
        
    except Exception as e:
        logger.error(f"Failed to get latest papers: {e}")
        raise HTTPException(status_code=500, detail="Failed to get latest papers")

@router.post("/arxiv/analyze/{paper_id}")
@require_auth([Permission.VIEW_AI_ANALYSIS])
async def analyze_arxiv_paper(
    paper_id: str,
    user = Depends(get_current_user),
    permissions = Depends(get_user_permissions)
):
    """Analyze a specific ArXiv paper for domain insights"""
    try:
        # This would typically fetch the paper first, then analyze
        # For demo purposes, we'll create a mock paper
        from app.services.arxiv_integration_service import ArXivPaper
        from datetime import datetime
        
        mock_paper = ArXivPaper(
            id=paper_id,
            title="Sample Research Paper",
            authors=["Dr. Sample"],
            abstract="This is a sample abstract for analysis purposes.",
            categories=["cs.AI"],
            published_date=datetime.now(),
            updated_date=datetime.now(),
            pdf_url=f"https://arxiv.org/pdf/{paper_id}.pdf",
            domain="healthcare"
        )
        
        analysis = await arxiv_integration_service.analyze_paper_content(mock_paper)
        
        return {
            "paper_id": paper_id,
            "analysis": analysis
        }
        
    except Exception as e:
        logger.error(f"Paper analysis failed: {e}")
        raise HTTPException(status_code=500, detail="Paper analysis failed")

@router.post("/arxiv/summary")
@require_auth([Permission.VIEW_AI_ANALYSIS])
async def generate_research_summary(
    domain: str = Body(..., description="Domain for summary"),
    paper_ids: List[str] = Body(..., description="List of paper IDs"),
    user = Depends(get_current_user),
    permissions = Depends(get_user_permissions)
):
    """Generate research summary from multiple papers"""
    try:
        # Mock papers for demo
        mock_papers = []
        for paper_id in paper_ids:
            from app.services.arxiv_integration_service import ArXivPaper
            mock_paper = ArXivPaper(
                id=paper_id,
                title=f"Research Paper {paper_id}",
                authors=[f"Author {paper_id}"],
                abstract=f"Abstract for paper {paper_id}",
                categories=["cs.AI"],
                published_date=datetime.now(),
                updated_date=datetime.now(),
                pdf_url=f"https://arxiv.org/pdf/{paper_id}.pdf",
                domain=domain
            )
            mock_papers.append(mock_paper)
        
        summary = await arxiv_integration_service.generate_domain_research_summary(mock_papers, domain)
        
        return summary
        
    except Exception as e:
        logger.error(f"Research summary generation failed: {e}")
        raise HTTPException(status_code=500, detail="Research summary generation failed")

@router.get("/arxiv/domains")
@require_auth([Permission.VIEW_SYSTEM_INFO])
async def get_active_arxiv_domains(
    user = Depends(get_current_user),
    permissions = Depends(get_user_permissions)
):
    """Get list of active ArXiv domains"""
    try:
        domains = arxiv_integration_service.get_active_domains()
        return {"active_domains": domains}
    except Exception as e:
        logger.error(f"Failed to get ArXiv domains: {e}")
        raise HTTPException(status_code=500, detail="Failed to get domains")

# ============================================================================
# WebAgent Endpoints
# ============================================================================

@router.post("/webagent/research")
@require_auth([Permission.VIEW_AI_ANALYSIS])
async def autonomous_web_research(
    request: WebResearchRequest,
    user = Depends(get_current_user),
    permissions = Depends(get_user_permissions)
):
    """
    Perform autonomous web research on domain-specific topics
    
    **Features:**
    - Multi-source information gathering
    - Domain-specific source validation
    - Credibility assessment
    - Information synthesis
    - Comprehensive research reports
    """
    try:
        research_result = await webagent_service.autonomous_web_research(
            query=request.query,
            domain=request.domain,
            max_results=request.max_results,
            content_types=request.content_types,
            time_filter=request.time_filter
        )
        
        return research_result
        
    except Exception as e:
        logger.error(f"Web research failed: {e}")
        raise HTTPException(status_code=500, detail="Web research failed")

@router.post("/webagent/verify")
@require_auth([Permission.VIEW_AI_ANALYSIS])
async def verify_domain_information(
    claim: str = Body(..., description="Claim to verify"),
    domain: str = Body(..., description="Domain type"),
    context: Optional[str] = Body(None, description="Additional context"),
    user = Depends(get_current_user),
    permissions = Depends(get_user_permissions)
):
    """
    Verify domain-specific claims against authoritative sources
    
    **Features:**
    - Multi-source verification
    - Domain-specific authority checking
    - Confidence assessment
    - Evidence compilation
    - Verification reports
    """
    try:
        verification_result = await webagent_service.verify_domain_information(
            claim=claim,
            domain=domain,
            context=context
        )
        
        return verification_result
        
    except Exception as e:
        logger.error(f"Information verification failed: {e}")
        raise HTTPException(status_code=500, detail="Information verification failed")

@router.post("/webagent/news")
@require_auth([Permission.VIEW_AI_ANALYSIS])
async def monitor_domain_news(
    domain: str = Body(..., description="Domain type"),
    topics: List[str] = Body(..., description="Topics to monitor"),
    sources: Optional[List[str]] = Body(None, description="Specific sources"),
    user = Depends(get_current_user),
    permissions = Depends(get_user_permissions)
):
    """
    Monitor domain-specific news and developments
    
    **Features:**
    - Real-time news monitoring
    - Domain-specific source filtering
    - Trend analysis
    - Impact assessment
    - News summarization
    """
    try:
        news_result = await webagent_service.monitor_domain_news(
            domain=domain,
            topics=topics,
            sources=sources
        )
        
        return news_result
        
    except Exception as e:
        logger.error(f"News monitoring failed: {e}")
        raise HTTPException(status_code=500, detail="News monitoring failed")

@router.get("/webagent/domains")
@require_auth([Permission.VIEW_SYSTEM_INFO])
async def get_active_webagent_domains(
    user = Depends(get_current_user),
    permissions = Depends(get_user_permissions)
):
    """Get list of active WebAgent domains"""
    try:
        domains = webagent_service.get_active_domains()
        return {"active_domains": domains}
    except Exception as e:
        logger.error(f"Failed to get WebAgent domains: {e}")
        raise HTTPException(status_code=500, detail="Failed to get domains")

# ============================================================================
# Domain Management Endpoints
# ============================================================================

@router.post("/domains/add")
@require_auth([Permission.ADMIN_ACCESS])
async def add_ecosystem_domain(
    domain_name: str = Body(..., description="Domain name"),
    guardrails_config: Optional[Dict[str, Any]] = Body(None, description="Guardrails configuration"),
    arxiv_config: Optional[Dict[str, Any]] = Body(None, description="ArXiv configuration"),
    webagent_config: Optional[Dict[str, Any]] = Body(None, description="WebAgent configuration"),
    user = Depends(get_current_user),
    permissions = Depends(get_user_permissions)
):
    """Add a new domain to all ecosystem services"""
    try:
        results = {}
        
        # Add to guardrails if config provided
        if guardrails_config:
            domain_type = DomainType(domain_name.lower())
            results["guardrails"] = await ai_guardrails_service.add_domain(domain_type, guardrails_config)
        
        # Add to ArXiv if config provided
        if arxiv_config:
            results["arxiv"] = await arxiv_integration_service.add_domain(domain_name, arxiv_config)
        
        # Add to WebAgent if config provided
        if webagent_config:
            results["webagent"] = await webagent_service.add_domain(domain_name, webagent_config)
        
        return {
            "domain": domain_name,
            "results": results,
            "message": f"Domain {domain_name} configuration completed"
        }
        
    except Exception as e:
        logger.error(f"Failed to add ecosystem domain: {e}")
        raise HTTPException(status_code=500, detail="Failed to add domain")

@router.delete("/domains/{domain_name}")
@require_auth([Permission.ADMIN_ACCESS])
async def remove_ecosystem_domain(
    domain_name: str,
    user = Depends(get_current_user),
    permissions = Depends(get_user_permissions)
):
    """Remove a domain from all ecosystem services"""
    try:
        results = {}
        
        # Remove from guardrails
        try:
            domain_type = DomainType(domain_name.lower())
            results["guardrails"] = await ai_guardrails_service.remove_domain(domain_type)
        except ValueError:
            results["guardrails"] = False
        
        # Remove from ArXiv
        results["arxiv"] = await arxiv_integration_service.remove_domain(domain_name)
        
        # Remove from WebAgent
        results["webagent"] = await webagent_service.remove_domain(domain_name)
        
        return {
            "domain": domain_name,
            "results": results,
            "message": f"Domain {domain_name} removed from ecosystem"
        }
        
    except Exception as e:
        logger.error(f"Failed to remove ecosystem domain: {e}")
        raise HTTPException(status_code=500, detail="Failed to remove domain")

@router.get("/domains/status")
@require_auth([Permission.VIEW_SYSTEM_INFO])
async def get_ecosystem_status(
    user = Depends(get_current_user),
    permissions = Depends(get_user_permissions)
):
    """Get comprehensive ecosystem status"""
    try:
        status = {
            "timestamp": datetime.now().isoformat(),
            "services": {
                "guardrails": {
                    "active": True,
                    "domains": ai_guardrails_service.get_active_domains()
                },
                "arxiv": {
                    "active": True,
                    "domains": arxiv_integration_service.get_active_domains()
                },
                "webagent": {
                    "active": True,
                    "domains": webagent_service.get_active_domains()
                }
            },
            "supported_domains": [
                "healthcare", "education", "agriculture", "finance",
                "legal", "manufacturing", "retail", "general"
            ]
        }
        
        return status
        
    except Exception as e:
        logger.error(f"Failed to get ecosystem status: {e}")
        raise HTTPException(status_code=500, detail="Failed to get ecosystem status") 