# Advanced RAG System Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                        API Layer                                 │
│  ┌─────────────────┐  ┌─────────────────┐  ┌────────────────┐  │
│  │  Add Document   │  │     Query       │  │   Get Stats    │  │
│  │   Endpoint      │  │   Endpoint      │  │   Endpoint     │  │
│  └────────┬────────┘  └────────┬────────┘  └────────┬───────┘  │
└───────────┼────────────────────┼────────────────────┼──────────┘
            │                    │                    │
┌───────────▼────────────────────▼────────────────────▼──────────┐
│                    Service Selection Layer                       │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────────┐  │
│  │ Minimal  │  │  Simple  │  │   Core   │  │     Full     │  │
│  │   RAG    │  │   RAG    │  │   RAG    │  │     RAG      │  │
│  └──────────┘  └────┬─────┘  └──────────┘  └──────────────┘  │
└─────────────────────┼───────────────────────────────────────────┘
                      │
            ┌─────────▼─────────┐
            │  Simple RAG Service│
            │  (Focus of Today) │
            └─────────┬─────────┘
                      │
┌─────────────────────┼───────────────────────────────────────────┐
│                     │         Core Components                    │
│  ┌──────────────────▼────────────────┐                         │
│  │     Document Processing            │                         │
│  │  • Chunking (512 chars)           │                         │
│  │  • Overlap (50 chars)             │                         │
│  │  • Max 1000 chunks/doc            │                         │
│  └──────────────────┬────────────────┘                         │
│                     │                                           │
│  ┌──────────────────▼────────────────┐  ┌───────────────────┐ │
│  │    Embedding Generation           │  │   Vector Store    │ │
│  │  • 384-dim vectors                │  │ • In-memory       │ │
│  │  • Batch processing               │──▶│ • Cosine sim     │ │
│  │  • Hash-based fallback            │  │ • Document map    │ │
│  └───────────────────────────────────┘  └───────────────────┘ │
│                                                                 │
│  ┌───────────────────────────────────┐  ┌───────────────────┐ │
│  │      Query Processing             │  │  Cache System     │ │
│  │  • Parallel retrieval (16 workers)│  │ • LRU Cache       │ │
│  │  • Hybrid search                  │◀─│ • 10K queries     │ │
│  │  • Reranking                      │  │ • Hit tracking    │ │
│  └───────────────────────────────────┘  └───────────────────┘ │
│                                                                 │
│  ┌───────────────────────────────────┐                         │
│  │      State Persistence            │                         │
│  │  • Pickle storage                 │                         │
│  │  • Auto-load on init              │                         │
│  │  • Save/restore functionality     │                         │
│  └───────────────────────────────────┘                         │
└─────────────────────────────────────────────────────────────────┘
```

## Data Flow

### Document Ingestion Flow
```
Document Input
    ↓
Type Detection (TEXT, PDF, DOCX, etc.)
    ↓
Content Cleaning
    ↓
Sentence Splitting
    ↓
Chunk Creation (with overlap)
    ↓
Batch Embedding Generation
    ↓
Parallel Storage (Vector Store + Chunk Store)
    ↓
Index Update
    ↓
Stats Update
```

### Query Processing Flow
```
User Query
    ↓
Cache Check ─────────► Cache Hit ─────► Return Cached Response
    ↓ (miss)
Query Embedding
    ↓
Parallel Similarity Search
    ↓
Threshold Filtering
    ↓
Reranking (if enabled)
    ↓
Context Preparation
    ↓
Response Generation
    ↓
Confidence Calculation
    ↓
Cache Update
    ↓
Return Response
```

## Key Performance Features

### 1. Parallel Processing
- **ThreadPoolExecutor**: 16 workers for concurrent operations
- **Batch Operations**: Process multiple chunks simultaneously
- **Async/Await**: Non-blocking I/O operations

### 2. Caching Strategy
- **Query-level caching**: Store complete responses
- **LRU eviction**: Maintain optimal cache size
- **Cache key generation**: SHA256 hash of query parameters

### 3. Memory Optimization
- **Chunking**: Limit memory per document
- **Lazy loading**: Load embeddings on demand
- **Efficient storage**: NumPy arrays for vectors

## Component Details

### DocumentChunk Structure
- Unique ID (parent_doc_id + chunk_index)
- Content (512 chars max)
- Metadata (type, index, source)
- Embedding (384-dimensional)
- Parent document reference
- Source path tracking

### Query Parameters
- Query text
- Domain filtering (optional)
- Document type filtering
- Result count (max_results)
- Similarity threshold
- Hybrid search toggle
- Reranking toggle
- Context window size
- Language specification

### Response Structure
- Query echo
- Generated response
- Retrieved chunks with metadata
- Confidence score (0-1)
- Source attribution
- Processing time (ms)
- Search strategy used
- Total documents searched

## Integration Points

### Current Implementation
- FastAPI REST endpoints
- In-memory storage
- Deterministic embeddings

### Future Integration Options
- **Vector Databases**: Weaviate, Pinecone, Qdrant
- **Embedding Models**: OpenAI, Cohere, Sentence-Transformers
- **LLM Providers**: OpenAI GPT, Anthropic Claude, Google PaLM
- **Storage Systems**: PostgreSQL, MongoDB, S3
- **Message Queues**: Redis, RabbitMQ, Kafka 