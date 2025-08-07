"""
Web Document Ingestion Service
Handles reading documents from websites, both downloadable and online-readable
"""

import asyncio
import aiohttp
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import logging
import re
import time
from typing import List, Dict, Optional, Union, Tuple
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import tempfile
import os

# Document processing libraries
import PyPDF2
import docx
import pandas as pd
from io import BytesIO
import fitz  # PyMuPDF for better PDF handling

# Web scraping libraries
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

logger = logging.getLogger(__name__)

@dataclass
class WebDocument:
    """Represents a document from the web"""
    url: str
    title: str
    content: str
    content_type: str  # 'pdf', 'docx', 'html', 'text', etc.
    metadata: Dict
    file_size: Optional[int] = None
    download_path: Optional[str] = None
    extraction_method: str = "unknown"  # 'download', 'scrape', 'api'

@dataclass
class WebIngestionConfig:
    """Configuration for web document ingestion"""
    max_concurrent_requests: int = 10
    request_timeout: int = 30
    user_agent: str = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    use_selenium: bool = True
    selenium_timeout: int = 10
    extract_images: bool = False
    follow_links: bool = False
    max_depth: int = 2
    allowed_domains: List[str] = None
    excluded_patterns: List[str] = None
    rate_limit_delay: float = 1.0

class WebDocumentIngestionService:
    """
    Service for ingesting documents from websites
    Handles both downloadable files and online-readable content
    """
    
    def __init__(self, config: WebIngestionConfig = None):
        self.config = config or WebIngestionConfig()
        self.session = None
        self.selenium_driver = None
        self.processed_urls = set()
        self.ingestion_stats = {
            "total_processed": 0,
            "successful": 0,
            "failed": 0,
            "downloads": 0,
            "scrapes": 0,
            "api_calls": 0
        }
        
        # Initialize session
        self._init_session()
        
        # Initialize Selenium if needed
        if self.config.use_selenium:
            self._init_selenium()
    
    def _init_session(self):
        """Initialize aiohttp session"""
        timeout = aiohttp.ClientTimeout(total=self.config.request_timeout)
        self.session = aiohttp.ClientSession(
            timeout=timeout,
            headers={"User-Agent": self.config.user_agent}
        )
    
    def _init_selenium(self):
        """Initialize Selenium WebDriver for JavaScript-heavy sites"""
        try:
            chrome_options = Options()
            chrome_options.add_argument("--headless")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument(f"--user-agent={self.config.user_agent}")
            
            self.selenium_driver = webdriver.Chrome(options=chrome_options)
            logger.info("Selenium WebDriver initialized successfully")
        except Exception as e:
            logger.warning(f"Failed to initialize Selenium: {str(e)}")
            self.config.use_selenium = False
    
    async def ingest_from_website(self, base_url: str, 
                                 document_types: List[str] = None,
                                 max_documents: int = 100) -> List[WebDocument]:
        """
        Ingest documents from a website
        """
        if document_types is None:
            document_types = ['pdf', 'docx', 'html', 'txt']
        
        logger.info(f"Starting web ingestion from: {base_url}")
        
        documents = []
        
        try:
            # Step 1: Discover downloadable documents
            downloadable_docs = await self._discover_downloadable_documents(base_url, document_types)
            logger.info(f"Found {len(downloadable_docs)} downloadable documents")
            
            # Step 2: Process downloadable documents
            for doc_url in downloadable_docs[:max_documents//2]:
                try:
                    doc = await self._process_downloadable_document(doc_url)
                    if doc:
                        documents.append(doc)
                        self.ingestion_stats["downloads"] += 1
                except Exception as e:
                    logger.error(f"Failed to process downloadable document {doc_url}: {str(e)}")
                    self.ingestion_stats["failed"] += 1
            
            # Step 3: Discover and process online-readable content
            online_docs = await self._discover_online_content(base_url, max_documents//2)
            logger.info(f"Found {len(online_docs)} online-readable pages")
            
            for page_url in online_docs:
                try:
                    doc = await self._process_online_content(page_url)
                    if doc:
                        documents.append(doc)
                        self.ingestion_stats["scrapes"] += 1
                except Exception as e:
                    logger.error(f"Failed to process online content {page_url}: {str(e)}")
                    self.ingestion_stats["failed"] += 1
            
            self.ingestion_stats["successful"] = len(documents)
            self.ingestion_stats["total_processed"] = len(downloadable_docs) + len(online_docs)
            
            logger.info(f"Web ingestion completed. Processed {len(documents)} documents")
            
        except Exception as e:
            logger.error(f"Web ingestion failed: {str(e)}")
        
        return documents
    
    async def _discover_downloadable_documents(self, base_url: str, 
                                             document_types: List[str]) -> List[str]:
        """Discover downloadable documents on the website"""
        discovered_urls = []
        
        try:
            # Get the main page
            async with self.session.get(base_url) as response:
                if response.status == 200:
                    html_content = await response.text()
                    
                    # Parse HTML to find document links
                    soup = BeautifulSoup(html_content, 'html.parser')
                    
                    # Find all links
                    links = soup.find_all('a', href=True)
                    
                    for link in links:
                        href = link.get('href')
                        if href:
                            full_url = urljoin(base_url, href)
                            
                            # Check if it's a document link
                            if self._is_document_link(full_url, document_types):
                                discovered_urls.append(full_url)
            
            # If configured to follow links, recursively search
            if self.config.follow_links:
                discovered_urls.extend(
                    await self._recursive_document_discovery(base_url, document_types)
                )
            
        except Exception as e:
            logger.error(f"Failed to discover documents: {str(e)}")
        
        return list(set(discovered_urls))  # Remove duplicates
    
    def _is_document_link(self, url: str, document_types: List[str]) -> bool:
        """Check if URL points to a document"""
        parsed_url = urlparse(url)
        path = parsed_url.path.lower()
        
        # Check file extensions
        for doc_type in document_types:
            if path.endswith(f'.{doc_type}'):
                return True
        
        # Check for common document patterns
        document_patterns = [
            r'/download/',
            r'/documents/',
            r'/files/',
            r'/pdf/',
            r'/docs/'
        ]
        
        for pattern in document_patterns:
            if re.search(pattern, path):
                return True
        
        return False
    
    async def _recursive_document_discovery(self, base_url: str, 
                                          document_types: List[str],
                                          depth: int = 0) -> List[str]:
        """Recursively discover documents by following links"""
        if depth >= self.config.max_depth:
            return []
        
        discovered_urls = []
        
        try:
            async with self.session.get(base_url) as response:
                if response.status == 200:
                    html_content = await response.text()
                    soup = BeautifulSoup(html_content, 'html.parser')
                    
                    links = soup.find_all('a', href=True)
                    
                    for link in links:
                        href = link.get('href')
                        if href:
                            full_url = urljoin(base_url, href)
                            
                            # Check domain restrictions
                            if self._is_allowed_domain(full_url):
                                # Check if it's a document
                                if self._is_document_link(full_url, document_types):
                                    discovered_urls.append(full_url)
                                # Recursively search internal pages
                                elif self._is_internal_link(full_url, base_url):
                                    sub_urls = await self._recursive_document_discovery(
                                        full_url, document_types, depth + 1
                                    )
                                    discovered_urls.extend(sub_urls)
            
            # Rate limiting
            await asyncio.sleep(self.config.rate_limit_delay)
            
        except Exception as e:
            logger.error(f"Recursive discovery failed for {base_url}: {str(e)}")
        
        return discovered_urls
    
    def _is_allowed_domain(self, url: str) -> bool:
        """Check if URL is from an allowed domain"""
        if not self.config.allowed_domains:
            return True
        
        parsed_url = urlparse(url)
        return parsed_url.netloc in self.config.allowed_domains
    
    def _is_internal_link(self, url: str, base_url: str) -> bool:
        """Check if URL is an internal link"""
        parsed_url = urlparse(url)
        parsed_base = urlparse(base_url)
        return parsed_url.netloc == parsed_base.netloc
    
    async def _discover_online_content(self, base_url: str, max_pages: int) -> List[str]:
        """Discover online-readable content pages"""
        discovered_urls = []
        
        try:
            # Get the main page
            async with self.session.get(base_url) as response:
                if response.status == 200:
                    html_content = await response.text()
                    soup = BeautifulSoup(html_content, 'html.parser')
                    
                    # Find content pages (articles, documentation, etc.)
                    content_links = self._find_content_links(soup, base_url)
                    discovered_urls.extend(content_links[:max_pages])
            
            # If configured to follow links, find more content
            if self.config.follow_links:
                more_urls = await self._recursive_content_discovery(base_url, max_pages)
                discovered_urls.extend(more_urls)
            
        except Exception as e:
            logger.error(f"Failed to discover online content: {str(e)}")
        
        return list(set(discovered_urls))[:max_pages]
    
    def _find_content_links(self, soup: BeautifulSoup, base_url: str) -> List[str]:
        """Find links to content pages"""
        content_urls = []
        
        # Common content page patterns
        content_patterns = [
            r'/article/',
            r'/blog/',
            r'/docs/',
            r'/documentation/',
            r'/guide/',
            r'/tutorial/',
            r'/help/',
            r'/faq/',
            r'/knowledge-base/'
        ]
        
        links = soup.find_all('a', href=True)
        
        for link in links:
            href = link.get('href')
            if href:
                full_url = urljoin(base_url, href)
                
                # Check if it matches content patterns
                for pattern in content_patterns:
                    if re.search(pattern, full_url.lower()):
                        content_urls.append(full_url)
                        break
        
        return content_urls
    
    async def _recursive_content_discovery(self, base_url: str, max_pages: int) -> List[str]:
        """Recursively discover content pages"""
        discovered_urls = []
        
        try:
            async with self.session.get(base_url) as response:
                if response.status == 200:
                    html_content = await response.text()
                    soup = BeautifulSoup(html_content, 'html.parser')
                    
                    content_links = self._find_content_links(soup, base_url)
                    discovered_urls.extend(content_links)
            
            await asyncio.sleep(self.config.rate_limit_delay)
            
        except Exception as e:
            logger.error(f"Recursive content discovery failed: {str(e)}")
        
        return discovered_urls[:max_pages]
    
    async def _process_downloadable_document(self, url: str) -> Optional[WebDocument]:
        """Process a downloadable document"""
        try:
            logger.info(f"Processing downloadable document: {url}")
            
            # Download the document
            async with self.session.get(url) as response:
                if response.status == 200:
                    content = await response.read()
                    content_type = response.headers.get('content-type', '')
                    
                    # Determine file type
                    file_type = self._determine_file_type(url, content_type, content)
                    
                    # Extract text based on file type
                    extracted_text = await self._extract_text_from_document(content, file_type)
                    
                    if extracted_text:
                        return WebDocument(
                            url=url,
                            title=self._extract_title_from_url(url),
                            content=extracted_text,
                            content_type=file_type,
                            metadata={
                                "source_url": url,
                                "content_type": content_type,
                                "file_size": len(content),
                                "extraction_method": "download"
                            },
                            file_size=len(content),
                            extraction_method="download"
                        )
            
        except Exception as e:
            logger.error(f"Failed to process downloadable document {url}: {str(e)}")
        
        return None
    
    async def _process_online_content(self, url: str) -> Optional[WebDocument]:
        """Process online-readable content"""
        try:
            logger.info(f"Processing online content: {url}")
            
            # Try regular HTTP request first
            try:
                async with self.session.get(url) as response:
                    if response.status == 200:
                        html_content = await response.text()
                        return await self._extract_content_from_html(html_content, url)
            except Exception as e:
                logger.warning(f"Regular HTTP failed for {url}, trying Selenium: {str(e)}")
            
            # Fallback to Selenium for JavaScript-heavy sites
            if self.config.use_selenium and self.selenium_driver:
                return await self._extract_content_with_selenium(url)
            
        except Exception as e:
            logger.error(f"Failed to process online content {url}: {str(e)}")
        
        return None
    
    async def _extract_content_from_html(self, html_content: str, url: str) -> Optional[WebDocument]:
        """Extract content from HTML"""
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            
            # Extract title
            title = soup.find('title')
            title_text = title.get_text() if title else self._extract_title_from_url(url)
            
            # Extract main content
            content = self._extract_main_content(soup)
            
            if content:
                return WebDocument(
                    url=url,
                    title=title_text,
                    content=content,
                    content_type="html",
                    metadata={
                        "source_url": url,
                        "extraction_method": "scrape",
                        "word_count": len(content.split())
                    },
                    extraction_method="scrape"
                )
            
        except Exception as e:
            logger.error(f"Failed to extract content from HTML: {str(e)}")
        
        return None
    
    def _extract_main_content(self, soup: BeautifulSoup) -> str:
        """Extract main content from HTML"""
        # Common content selectors
        content_selectors = [
            'main',
            'article',
            '.content',
            '.main-content',
            '#content',
            '#main',
            '.post-content',
            '.entry-content',
            '.documentation-content'
        ]
        
        # Try content selectors first
        for selector in content_selectors:
            content_elem = soup.select_one(selector)
            if content_elem:
                text = content_elem.get_text(separator=' ', strip=True)
                if len(text) > 100:  # Minimum content length
                    return text
        
        # Fallback: extract from body
        body = soup.find('body')
        if body:
            # Remove navigation, footer, sidebar
            for elem in body.find_all(['nav', 'footer', 'aside', 'header']):
                elem.decompose()
            
            text = body.get_text(separator=' ', strip=True)
            return text
        
        return ""
    
    async def _extract_content_with_selenium(self, url: str) -> Optional[WebDocument]:
        """Extract content using Selenium for JavaScript-heavy sites"""
        try:
            self.selenium_driver.get(url)
            
            # Wait for page to load
            WebDriverWait(self.selenium_driver, self.config.selenium_timeout).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # Get page source
            html_content = self.selenium_driver.page_source
            
            # Extract content using the same method
            return await self._extract_content_from_html(html_content, url)
            
        except Exception as e:
            logger.error(f"Selenium extraction failed for {url}: {str(e)}")
        
        return None
    
    def _determine_file_type(self, url: str, content_type: str, content: bytes) -> str:
        """Determine the file type"""
        # Check URL extension
        parsed_url = urlparse(url)
        path = parsed_url.path.lower()
        
        if path.endswith('.pdf'):
            return 'pdf'
        elif path.endswith('.docx'):
            return 'docx'
        elif path.endswith('.doc'):
            return 'doc'
        elif path.endswith('.txt'):
            return 'txt'
        elif path.endswith('.csv'):
            return 'csv'
        elif path.endswith('.json'):
            return 'json'
        
        # Check content type
        if 'pdf' in content_type.lower():
            return 'pdf'
        elif 'word' in content_type.lower() or 'docx' in content_type.lower():
            return 'docx'
        elif 'text' in content_type.lower():
            return 'txt'
        
        # Check magic bytes
        if content.startswith(b'%PDF'):
            return 'pdf'
        elif content.startswith(b'PK'):
            return 'docx'
        
        return 'unknown'
    
    async def _extract_text_from_document(self, content: bytes, file_type: str) -> str:
        """Extract text from different document types"""
        try:
            if file_type == 'pdf':
                return await self._extract_text_from_pdf(content)
            elif file_type == 'docx':
                return await self._extract_text_from_docx(content)
            elif file_type == 'txt':
                return content.decode('utf-8', errors='ignore')
            elif file_type == 'csv':
                return await self._extract_text_from_csv(content)
            elif file_type == 'json':
                return await self._extract_text_from_json(content)
            else:
                # Try to decode as text
                return content.decode('utf-8', errors='ignore')
                
        except Exception as e:
            logger.error(f"Failed to extract text from {file_type} document: {str(e)}")
            return ""
    
    async def _extract_text_from_pdf(self, content: bytes) -> str:
        """Extract text from PDF"""
        try:
            # Use PyMuPDF for better text extraction
            doc = fitz.open(stream=content, filetype="pdf")
            text = ""
            
            for page in doc:
                text += page.get_text()
            
            doc.close()
            return text
            
        except Exception as e:
            logger.error(f"PyMuPDF extraction failed, trying PyPDF2: {str(e)}")
            
            # Fallback to PyPDF2
            try:
                pdf_file = BytesIO(content)
                pdf_reader = PyPDF2.PdfReader(pdf_file)
                text = ""
                
                for page in pdf_reader.pages:
                    text += page.extract_text()
                
                return text
                
            except Exception as e2:
                logger.error(f"PyPDF2 extraction also failed: {str(e2)}")
                return ""
    
    async def _extract_text_from_docx(self, content: bytes) -> str:
        """Extract text from DOCX"""
        try:
            doc = docx.Document(BytesIO(content))
            text = ""
            
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            
            return text
            
        except Exception as e:
            logger.error(f"Failed to extract text from DOCX: {str(e)}")
            return ""
    
    async def _extract_text_from_csv(self, content: bytes) -> str:
        """Extract text from CSV"""
        try:
            df = pd.read_csv(BytesIO(content))
            return df.to_string()
            
        except Exception as e:
            logger.error(f"Failed to extract text from CSV: {str(e)}")
            return ""
    
    async def _extract_text_from_json(self, content: bytes) -> str:
        """Extract text from JSON"""
        try:
            data = json.loads(content.decode('utf-8'))
            return json.dumps(data, indent=2)
            
        except Exception as e:
            logger.error(f"Failed to extract text from JSON: {str(e)}")
            return ""
    
    def _extract_title_from_url(self, url: str) -> str:
        """Extract title from URL"""
        parsed_url = urlparse(url)
        path = parsed_url.path
        
        # Remove file extension
        title = os.path.splitext(os.path.basename(path))[0]
        
        # Replace dashes and underscores with spaces
        title = re.sub(r'[-_]', ' ', title)
        
        # Capitalize words
        title = title.title()
        
        return title if title else "Untitled Document"
    
    def get_ingestion_stats(self) -> Dict:
        """Get ingestion statistics"""
        return self.ingestion_stats.copy()
    
    async def close(self):
        """Clean up resources"""
        if self.session:
            await self.session.close()
        
        if self.selenium_driver:
            self.selenium_driver.quit()

# Convenience functions
async def ingest_from_website(url: str, 
                             document_types: List[str] = None,
                             max_documents: int = 100) -> List[WebDocument]:
    """Convenience function to ingest documents from a website"""
    service = WebDocumentIngestionService()
    try:
        documents = await service.ingest_from_website(url, document_types, max_documents)
        return documents
    finally:
        await service.close()

async def ingest_multiple_websites(urls: List[str],
                                  document_types: List[str] = None,
                                  max_documents_per_site: int = 50) -> List[WebDocument]:
    """Ingest documents from multiple websites"""
    all_documents = []
    
    for url in urls:
        try:
            documents = await ingest_from_website(url, document_types, max_documents_per_site)
            all_documents.extend(documents)
            logger.info(f"Successfully ingested {len(documents)} documents from {url}")
        except Exception as e:
            logger.error(f"Failed to ingest from {url}: {str(e)}")
    
    return all_documents 