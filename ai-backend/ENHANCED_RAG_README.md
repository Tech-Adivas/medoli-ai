# 🚀 Enhanced RAG System - Comprehensive Document Processing & AI Integration

## 📋 Overview

The Enhanced RAG (Retrieval-Augmented Generation) System is a comprehensive solution that supports **any document type** and integrates with **multiple external AI providers**. It provides high-performance document processing with concurrent loading from multiple sources.

## ✨ Key Features

### 🔧 **Universal Document Type Support**
- **Text Documents**: PDF, DOCX, DOC, RTF, TXT, MD, HTML, XML, JSON, CSV, TSV
- **Image Documents**: JPG, JPEG, PNG, GIF, BMP, TIFF, WEBP, SVG (with OCR)
- **Audio Documents**: MP3, WAV, FLAC, AAC, OGG, M4A (with transcription)
- **Video Documents**: MP4, AVI, MOV, WMV, FLV, WEBM, MKV (with audio extraction)
- **Archive Documents**: ZIP, RAR, TAR, GZ, BZ2, 7Z
- **Code Documents**: Python, JavaScript, TypeScript, Java, C++, C#, PHP, Ruby, Go, Rust, Swift, Kotlin, Scala
- **Data Documents**: XLSX, XLS, SQL, YAML, TOML, INI, CONF
- **Presentation Documents**: PPTX, PPT, KEY, ODP

### 🤖 **Multi-AI Provider Integration**
- **OpenAI**: GPT-4, GPT-3.5-turbo, GPT-4-turbo
- **Anthropic**: Claude-3-sonnet, Claude-3-haiku, Claude-3-opus
- **Google**: Gemini-1.5-pro, Gemini-1.5-flash, Gemini-2.0
- **Cohere**: Command, Command-light, Command-nightly
- **Mistral**: Mistral-large, Mistral-medium, Mistral-small

### 🌐 **Web Search Integration**
- **Google Custom Search API**
- **Bing Search API**
- **DuckDuckGo API** (free)

### ☁️ **Cloud Storage Support**
- **AWS S3**
- **Google Cloud Storage**
- **Azure Blob Storage**

### ⚡ **High-Performance Features**
- **Concurrent Processing**: All sources run simultaneously
- **Batch Processing**: Memory-efficient large document handling
- **Retry Mechanisms**: Automatic retry with exponential backoff
- **Caching**: Intelligent response caching
- **Metadata Extraction**: Automatic document property extraction

## 🚀 Quick Start

### 1. **Installation**

```bash
cd ai-backend
pip install -r requirements.txt
```

### 2. **Configuration**

Copy the configuration file:
```bash
cp config/enhanced_rag_config.env .env
```

Edit `.env` with your API keys:
```env
# AI Provider API Keys
OPENAI_API_KEY=your_openai_api_key_here
ANTHROPIC_API_KEY=your_anthropic_api_key_here
GOOGLE_API_KEY=your_google_ai_api_key_here
COHERE_API_KEY=your_cohere_api_key_here
MISTRAL_API_KEY=your_mistral_api_key_here

# Web Search API Keys
GOOGLE_SEARCH_API_KEY=your_google_search_api_key_here
GOOGLE_SEARCH_CX=your_google_search_cx_here
BING_SEARCH_API_KEY=your_bing_search_api_key_here

# Cloud Storage (optional)
AWS_S3_ENABLED=false
AWS_ACCESS_KEY_ID=your_aws_access_key_id_here
AWS_SECRET_ACCESS_KEY=your_aws_secret_access_key_here
```

### 3. **Run the Enhanced RAG System**

```bash
python scripts/run_enhanced_rag.py
```

## 📚 Usage Examples

### **Basic Document Loading**

```python
from app.services.enhanced_document_loader import EnhancedDocumentLoader, DocumentSource
from app.services.advanced_rag_simple import AdvancedRAGService

# Initialize RAG service
rag_service = AdvancedRAGService()
await rag_service.initialize()

# Create enhanced loader
loader = EnhancedDocumentLoader(rag_service)

# Define document sources
sources = [
    DocumentSource(
        name="Local Documents",
        source_type="local",
        path="./documents",
        metadata={"category": "local"}
    ),
    DocumentSource(
        name="AI Query",
        source_type="ai_provider",
        path="What are the latest developments in medical AI?",
        ai_provider="openai"
    )
]

# Load documents concurrently
results = await loader.load_all_documents_concurrent(sources)
```

### **AI Provider Queries**

```python
from app.services.enhanced_document_loader import AIProviderQuery

# Query OpenAI
ai_query = AIProviderQuery(
    provider="openai",
    query="Explain the benefits of RAG systems",
    model="gpt-4",
    max_tokens=1000
)

response = await loader.query_ai_provider(ai_query)
print(response['content'])
```

### **Web Search Integration**

```python
from app.services.enhanced_document_loader import WebSearchQuery

# Search the web
web_query = WebSearchQuery(
    query="medical AI developments 2024",
    search_engine="google",
    max_results=10
)

results = await loader.query_web_search(web_query)
for result in results:
    print(f"Title: {result['title']}")
    print(f"Snippet: {result['snippet']}")
```

### **Cloud Storage Integration**

```python
# AWS S3
s3_source = DocumentSource(
    name="S3 Documents",
    source_type="cloud",
    path="s3://my-bucket/documents",
    metadata={"category": "cloud"}
)

# Google Cloud Storage
gcs_source = DocumentSource(
    name="GCS Documents",
    source_type="cloud",
    path="gs://my-bucket/documents",
    metadata={"category": "cloud"}
)
```

## 🔧 Advanced Features

### **Batch Processing**

```python
# Process documents in batches for memory efficiency
batch_results = await loader.process_documents_in_batches(sources, batch_size=50)
```

### **Retry with Backoff**

```python
# Automatic retry with exponential backoff
response = await loader.retry_with_backoff(
    loader.query_ai_provider,
    ai_query,
    max_retries=3,
    base_delay=1.0
)
```

### **Metadata Extraction**

```python
# Extract document metadata
metadata = await loader.extract_metadata_from_document(file_path, doc_type)
print(f"Title: {metadata.get('title')}")
print(f"Author: {metadata.get('author')}")
print(f"Page Count: {metadata.get('page_count')}")
```

## 📊 Performance Monitoring

The system provides comprehensive performance monitoring:

```python
# Get health status
health = await rag_service.get_health_status()
print(f"Total Documents: {health['total_documents']}")
print(f"Total Chunks: {health['total_chunks']}")
print(f"Cache Hit Rate: {health['cache_hit_rate']:.2%}")
```

## 🛠️ Configuration Options

### **Performance Settings**
```env
MAX_WORKERS=16
CHUNK_SIZE=512
CHUNK_OVERLAP=50
MAX_CHUNKS_PER_DOCUMENT=1000
```

### **AI Provider Priority**
```env
OPENAI_PRIORITY=1
ANTHROPIC_PRIORITY=2
GOOGLE_PRIORITY=3
COHERE_PRIORITY=4
MISTRAL_PRIORITY=5
```

### **Document Processing**
```env
ENABLE_PDF_PROCESSING=true
ENABLE_IMAGE_OCR=true
ENABLE_AUDIO_TRANSCRIPTION=true
ENABLE_VIDEO_PROCESSING=true
ENABLE_CODE_PROCESSING=true
```

## 🔒 Security & Compliance

### **Data Encryption**
```env
ENABLE_ENCRYPTION=false
ENCRYPTION_KEY=your_encryption_key_here
```

### **Compliance Settings**
```env
ENABLE_HIPAA_COMPLIANCE=false
ENABLE_GDPR_COMPLIANCE=false
ENABLE_DATA_RETENTION_POLICY=false
```

## 🚀 Deployment

### **Development**
```bash
python scripts/run_enhanced_rag.py
```

### **Production**
```bash
# Set production environment
export ENVIRONMENT=production
export DEBUG_MODE=false

# Run with multiple workers
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

## 📈 Monitoring & Logging

### **Performance Metrics**
- Document processing time
- AI provider response times
- Cache hit rates
- Error rates and retry attempts

### **Logging**
```python
import structlog
logger = structlog.get_logger()
logger.info("Document processed", doc_id=doc_id, processing_time=time_ms)
```

## 🔧 Troubleshooting

### **Common Issues**

1. **API Key Errors**
   ```
   Error: API key not found for openai
   Solution: Set OPENAI_API_KEY in .env file
   ```

2. **Document Type Not Supported**
   ```
   Error: Unknown document type
   Solution: Check if file extension is in EnhancedDocumentType enum
   ```

3. **Memory Issues**
   ```
   Error: Out of memory
   Solution: Reduce batch_size or increase system memory
   ```

### **Debug Mode**
```env
DEBUG_MODE=true
LOG_LEVEL=DEBUG
```

## 📚 API Reference

### **DocumentSource**
```python
@dataclass
class DocumentSource:
    name: str
    source_type: str  # "upload", "local", "cloud", "web", "ai_provider"
    path: str
    metadata: Dict[str, Any] = None
    priority: int = 1
    ai_provider: str = None
    batch_size: int = 100
    retry_attempts: int = 3
```

### **AIProviderQuery**
```python
@dataclass
class AIProviderQuery:
    provider: str  # "openai", "anthropic", "google", "cohere", "mistral"
    query: str
    model: str = None
    max_tokens: int = 1000
    temperature: float = 0.7
    context: Dict[str, Any] = None
```

### **WebSearchQuery**
```python
@dataclass
class WebSearchQuery:
    query: str
    search_engine: str = "google"  # "google", "bing", "duckduckgo"
    max_results: int = 10
    language: str = "en"
    region: str = "us"
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Add your enhancements
4. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue on GitHub
- Check the troubleshooting section
- Review the configuration options

---

**🎉 The Enhanced RAG System is ready to handle any document type and integrate with multiple AI providers!** 