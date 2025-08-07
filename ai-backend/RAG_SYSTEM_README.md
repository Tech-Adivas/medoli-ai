# 🏥 Medical RAG System - Complete Implementation

## Overview

The Medical RAG (Retrieval-Augmented Generation) system provides advanced medical knowledge retrieval and context-aware AI responses for the Medoli AI healthcare platform. This system enables users to query medical knowledge bases and receive evidence-based responses with source attribution.

## 🚀 Features

### Core RAG Capabilities
- **Vector-based Document Retrieval**: Advanced semantic search using embeddings
- **Medical Knowledge Base**: Pre-loaded clinical guidelines, drug information, and protocols
- **Multi-Specialty Support**: Cardiology, neurology, oncology, pediatrics, emergency, psychiatry, surgery, radiology
- **Document Type Classification**: Clinical guidelines, drug information, disease encyclopedia, symptom guides, treatment protocols
- **Confidence Scoring**: Intelligent confidence assessment for responses
- **Source Attribution**: Transparent source tracking and citation

### Advanced Features
- **Auto-Detection**: Automatic specialty and document type detection from queries
- **Hybrid Search**: Combines semantic and keyword-based retrieval
- **Reranking**: Advanced document reranking for improved relevance
- **Fallback Systems**: Graceful degradation when external services are unavailable
- **Real-time Health Monitoring**: Service status and performance metrics

## 🏗️ Architecture

### Backend Components

#### 1. Medical RAG Service (`medical_rag_service.py`)
```python
class MedicalRAGService:
    - Vector database integration (ChromaDB + fallback)
    - Embedding model management (SentenceTransformers)
    - Document indexing and retrieval
    - Response generation with context
    - Health monitoring and statistics
```

#### 2. RAG API Routes (`rag_routes.py`)
```python
Endpoints:
- POST /api/rag/query - Query medical knowledge
- GET /api/rag/specialties - Get available specialties
- GET /api/rag/document-types - Get document types
- GET /api/rag/health - Service health status
- GET /api/rag/stats - Service statistics
```

#### 3. Frontend Service (`ragService.ts`)
```typescript
class RAGService:
    - API integration with authentication
    - Enhanced query processing
    - Auto-detection algorithms
    - Response formatting and display
```

#### 4. UI Component (`MedicalRAGInterface.tsx`)
```typescript
Features:
- Professional medical interface
- Real-time health status
- Advanced query options
- Response visualization
- Source attribution display
```

## 📦 Installation

### 1. Install RAG Dependencies
```bash
cd ai-backend

# Install essential dependencies (recommended)
pip install -r requirements_rag_essential.txt

# Or install full dependencies (if all packages are available)
# pip install -r requirements_rag.txt
```

### 2. Initialize Vector Database
```bash
# ChromaDB will be automatically initialized on first run
# Data will be stored in ./medical_rag_db/
```

### 3. Start the Application
```bash
# Backend
cd ai-backend
python -m uvicorn app.main:app --reload

# Frontend
cd webapp
npm start
```

## 🔧 Configuration

### Environment Variables
```bash
# RAG System Configuration
RAG_VECTOR_DB_PATH=./medical_rag_db
RAG_EMBEDDING_MODEL=all-MiniLM-L6-v2
RAG_SIMILARITY_THRESHOLD=0.7
RAG_MAX_RESULTS=5
RAG_ENABLE_RERANKING=true
```

### Medical Knowledge Base
The system comes pre-loaded with:
- **Clinical Guidelines**: Hypertension, diabetes, chest pain protocols
- **Drug Information**: Metformin, aspirin, and other common medications
- **Disease Encyclopedia**: Hypertension, diabetes, and other conditions
- **Symptom Guides**: Chest pain, shortness of breath evaluation
- **Treatment Protocols**: Step-by-step treatment procedures

## 📚 Usage

### Basic Query
```typescript
// Frontend
const response = await ragService.queryMedicalKnowledge({
  query: "What are the symptoms of hypertension?",
  max_results: 5
});
```

### Enhanced Query with Auto-Detection
```typescript
// Automatic specialty and document type detection
const response = await ragService.enhancedMedicalQuery(
  "How is diabetes treated?",
  {
    autoDetectSpecialty: true,
    maxResults: 5,
    includeSources: true
  }
);
```

### Manual Configuration
```typescript
// Manual specialty and document type selection
const response = await ragService.queryMedicalKnowledge({
  query: "Chest pain evaluation",
  specialty: "emergency",
  document_types: ["clinical_guideline", "symptom_guide"],
  max_results: 3,
  similarity_threshold: 0.8
});
```

### API Usage
```bash
# Query medical knowledge
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "query": "What are the symptoms of hypertension?",
    "max_results": 5
  }'

# Get health status
curl "http://localhost:8000/api/rag/health"
```

## 🎯 Medical Specialties

The system supports 8 medical specialties with keyword-based detection:

| Specialty | Keywords | Description |
|-----------|----------|-------------|
| Cardiology | heart, cardiac, cardiovascular, chest pain, arrhythmia | Heart and cardiovascular system |
| Neurology | brain, neurological, stroke, seizure, headache | Nervous system and brain disorders |
| Oncology | cancer, tumor, malignant, chemotherapy, radiation | Cancer and tumor treatment |
| Pediatrics | child, pediatric, infant, adolescent, growth | Child and adolescent medicine |
| Emergency | emergency, urgent, critical, trauma, acute | Emergency and critical care |
| Psychiatry | mental, psychiatric, depression, anxiety, mood | Mental health and psychiatric disorders |
| Surgery | surgical, operation, procedure, postoperative, wound | Surgical procedures and interventions |
| Radiology | imaging, x-ray, mri, ct, ultrasound, scan | Medical imaging and diagnostic radiology |

## 📄 Document Types

| Type | Description | Use Cases |
|------|-------------|-----------|
| Clinical Guidelines | Evidence-based clinical practice guidelines | Diagnosis, treatment protocols |
| Drug Information | Medication details, dosages, side effects | Prescription queries, drug interactions |
| Disease Encyclopedia | Comprehensive disease information | Condition descriptions, pathophysiology |
| Symptom Guide | Symptom identification and evaluation | Symptom assessment, differential diagnosis |
| Treatment Protocol | Treatment procedures and protocols | Therapeutic interventions, care plans |

## 🔍 Query Processing Pipeline

1. **Query Analysis**
   - Text preprocessing and normalization
   - Specialty detection (if auto-detection enabled)
   - Document type detection

2. **Vector Retrieval**
   - Query embedding generation
   - Similarity search in vector database
   - Top-k document retrieval

3. **Reranking** (if enabled)
   - Relevance score calculation
   - Document reranking based on medical context
   - Confidence assessment

4. **Response Generation**
   - Context preparation from retrieved documents
   - RAG prompt creation
   - AI response generation with source attribution

5. **Response Enhancement**
   - Confidence score calculation
   - Source extraction and formatting
   - Metadata enrichment

## 📊 Performance Metrics

### Response Quality
- **Confidence Scoring**: 0.0-1.0 scale with qualitative labels
- **Processing Time**: Real-time performance monitoring
- **Source Attribution**: Transparent source tracking
- **Document Count**: Number of relevant documents retrieved

### Health Monitoring
- **Service Status**: Online/offline status
- **Vector Store**: ChromaDB availability
- **Embedding Model**: SentenceTransformer status
- **Document Count**: Total indexed documents

## 🛠️ Development

### Adding New Documents
```python
# Add new medical document
document = MedicalDocument(
    id="new_guideline_001",
    title="New Clinical Guideline",
    content="Guideline content...",
    document_type=MedicalDocumentType.CLINICAL_GUIDELINE,
    specialty="cardiology",
    source="New Source",
    confidence_score=0.95
)

await rag_service.add_document(document)
```

### Customizing Embeddings
```python
# Use different embedding model
from sentence_transformers import SentenceTransformer

embedding_model = SentenceTransformer('all-mpnet-base-v2')  # Alternative model
```

### Extending Specialties
```python
# Add new specialty
specialty_mappings = {
    "dermatology": ["skin", "dermatological", "rash", "lesion", "dermatitis"],
    # ... existing specialties
}
```

## 🔒 Security & Compliance

### Data Privacy
- All medical data is processed locally
- No external API calls for sensitive queries
- HIPAA-compliant data handling

### Authentication
- JWT-based authentication required
- Role-based access control
- Audit logging for all queries

### Compliance
- Medical data encryption at rest
- Secure API endpoints
- Audit trail maintenance

## 🚨 Troubleshooting

### Common Issues

1. **ChromaDB Connection Failed**
   ```bash
   # Check if ChromaDB is installed
   pip install chromadb
   
   # Verify database path permissions
   chmod 755 ./medical_rag_db
   ```

2. **Embedding Model Loading Failed**
   ```bash
   # Install SentenceTransformers
   pip install sentence-transformers
   
   # Check available models
   python -c "from sentence_transformers import SentenceTransformer; print(SentenceTransformer.available_models())"
   ```

3. **Memory Issues**
   ```bash
   # Reduce embedding dimensions
   # Use smaller model: 'all-MiniLM-L6-v2' instead of 'all-mpnet-base-v2'
   ```

### Performance Optimization

1. **Vector Database**
   - Use SSD storage for better I/O performance
   - Increase memory allocation for ChromaDB
   - Consider GPU acceleration for embeddings

2. **Embedding Model**
   - Use quantized models for faster inference
   - Batch processing for multiple queries
   - Model caching for repeated queries

## 📈 Future Enhancements

### Planned Features
- **Multi-modal RAG**: Image and text combined retrieval
- **Real-time Updates**: Live medical knowledge base updates
- **Advanced NLP**: Medical entity recognition and extraction
- **Collaborative Filtering**: User preference-based recommendations
- **Blockchain Integration**: Immutable medical knowledge verification

### Scalability Improvements
- **Distributed Vector Search**: Multi-node ChromaDB deployment
- **Caching Layer**: Redis-based response caching
- **Load Balancing**: Multiple RAG service instances
- **CDN Integration**: Global content delivery

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## 📄 License

This RAG system is part of the Medoli AI platform and follows the same licensing terms.

## 🆘 Support

For technical support or questions about the RAG system:
- Create an issue in the repository
- Contact the development team
- Check the troubleshooting section above

---

**Note**: This RAG system is designed for medical information retrieval and should not replace professional medical consultation. All responses should be verified by qualified healthcare professionals. 