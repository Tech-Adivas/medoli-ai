/**
 * Enhanced RAG Service - Comprehensive Document Processing & AI Integration
 * Provides frontend integration with the Enhanced RAG system
 */

export interface EnhancedRAGQueryRequest {
  query: string;
  domain?: string;
  document_types?: string[];
  max_results?: number;
  similarity_threshold?: number;
  include_metadata?: boolean;
  use_hybrid_search?: boolean;
  enable_reranking?: boolean;
  context_window_size?: number;
  language?: string;
}

export interface EnhancedRAGQueryResponse {
  query: string;
  response: string;
  retrieved_chunks: DocumentChunk[];
  confidence_score: number;
  sources_used: string[];
  processing_time_ms: number;
  metadata: Record<string, any>;
  search_strategy: string;
  total_documents_searched: number;
}

export interface DocumentChunk {
  id: string;
  content: string;
  metadata: Record<string, any>;
  chunk_index: number;
  parent_document_id: string;
  source_path: string;
}

export interface DocumentSource {
  name: string;
  source_type: 'upload' | 'local' | 'cloud' | 'web' | 'ai_provider';
  path: string;
  metadata?: Record<string, any>;
  priority?: number;
  ai_provider?: string;
  batch_size?: number;
  retry_attempts?: number;
}

export interface DocumentLoadResult {
  source_name: string;
  source_type: string;
  documents_added: number;
  chunks_created: number;
  processing_time_ms: number;
  success: boolean;
  error_message?: string;
  document_ids?: string[];
  ai_provider_responses?: any[];
  metadata_extracted?: Record<string, any>;
}

export interface AIProviderQuery {
  provider: 'openai' | 'anthropic' | 'google' | 'cohere' | 'mistral';
  query: string;
  model?: string;
  max_tokens?: number;
  temperature?: number;
  context?: Record<string, any>;
}

export interface WebSearchQuery {
  query: string;
  search_engine?: 'google' | 'bing' | 'duckduckgo';
  max_results?: number;
  language?: string;
  region?: string;
}

export interface EnhancedRAGHealthStatus {
  initialized: boolean;
  total_documents: number;
  total_chunks: number;
  queries_processed: number;
  avg_query_time_ms: number;
  cache_hits: number;
  cache_misses: number;
  cache_hit_rate: number;
}

export interface AIProviderResponse {
  content: string;
  provider: string;
  model?: string;
  tokens_used?: number;
  confidence?: number;
  latency_ms?: number;
  error?: string;
}

export interface WebSearchResult {
  title: string;
  snippet: string;
  link: string;
  source: string;
}

export interface DocumentType {
  value: string;
  label: string;
  description: string;
  category: 'text' | 'image' | 'audio' | 'video' | 'archive' | 'code' | 'data' | 'presentation';
}

export interface UploadedDocument {
  id: string;
  name: string;
  size: number;
  type: string;
  status: 'uploading' | 'processing' | 'completed' | 'error';
  progress: number;
  content?: string;
  metadata?: Record<string, any>;
}

class EnhancedRAGService {
  private baseUrl: string;
  private authToken: string | null = null;

  constructor() {
    this.baseUrl = process.env.REACT_APP_API_URL || 'http://localhost:8000';
    this.authToken = localStorage.getItem('authToken');
  }

  /**
   * Set authentication token
   */
  setAuthToken(token: string): void {
    this.authToken = token;
    localStorage.setItem('authToken', token);
  }

  /**
   * Clear authentication token
   */
  clearAuthToken(): void {
    this.authToken = null;
    localStorage.removeItem('authToken');
  }

  /**
   * Get request headers with authentication
   */
  private getHeaders(): HeadersInit {
    const headers: HeadersInit = {
      'Content-Type': 'application/json',
    };

    if (this.authToken) {
      headers['Authorization'] = `Bearer ${this.authToken}`;
    }

    return headers;
  }

  /**
   * Query the Enhanced RAG system
   */
  async queryEnhancedRAG(request: EnhancedRAGQueryRequest): Promise<EnhancedRAGQueryResponse> {
    try {
      const response = await fetch(`${this.baseUrl}/api/enhanced-rag/query`, {
        method: 'POST',
        headers: this.getHeaders(),
        body: JSON.stringify(request),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      return data;
    } catch (error) {
      console.error('Enhanced RAG query failed:', error);
      throw error;
    }
  }

  /**
   * Load documents from multiple sources concurrently
   */
  async loadDocumentsFromSources(sources: DocumentSource[]): Promise<DocumentLoadResult[]> {
    try {
      const response = await fetch(`${this.baseUrl}/api/enhanced-rag/load-documents`, {
        method: 'POST',
        headers: this.getHeaders(),
        body: JSON.stringify({ sources }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      return data.results;
    } catch (error) {
      console.error('Document loading failed:', error);
      throw error;
    }
  }

  /**
   * Query AI provider directly
   */
  async queryAIProvider(aiQuery: AIProviderQuery): Promise<AIProviderResponse> {
    try {
      const response = await fetch(`${this.baseUrl}/api/enhanced-rag/ai-provider`, {
        method: 'POST',
        headers: this.getHeaders(),
        body: JSON.stringify(aiQuery),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      return data;
    } catch (error) {
      console.error('AI provider query failed:', error);
      throw error;
    }
  }

  /**
   * Perform web search
   */
  async performWebSearch(webQuery: WebSearchQuery): Promise<WebSearchResult[]> {
    try {
      const response = await fetch(`${this.baseUrl}/api/enhanced-rag/web-search`, {
        method: 'POST',
        headers: this.getHeaders(),
        body: JSON.stringify(webQuery),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      return data.results;
    } catch (error) {
      console.error('Web search failed:', error);
      throw error;
    }
  }

  /**
   * Upload document to the RAG system
   */
  async uploadDocument(file: File, metadata?: Record<string, any>): Promise<{ document_id: string; chunks_created: number }> {
    try {
      const formData = new FormData();
      formData.append('file', file);
      if (metadata) {
        formData.append('metadata', JSON.stringify(metadata));
      }

      const response = await fetch(`${this.baseUrl}/api/enhanced-rag/upload-document`, {
        method: 'POST',
        headers: {
          'Authorization': this.authToken ? `Bearer ${this.authToken}` : '',
        },
        body: formData,
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      return data;
    } catch (error) {
      console.error('Document upload failed:', error);
      throw error;
    }
  }

  /**
   * Get health status of the Enhanced RAG system
   */
  async getHealthStatus(): Promise<EnhancedRAGHealthStatus> {
    try {
      const response = await fetch(`${this.baseUrl}/api/enhanced-rag/health`, {
        method: 'GET',
        headers: this.getHeaders(),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      return data;
    } catch (error) {
      console.error('Health status check failed:', error);
      throw error;
    }
  }

  /**
   * Get available document types
   */
  getAvailableDocumentTypes(): DocumentType[] {
    return [
      // Text-based documents
      { value: 'text', label: 'Text Files', description: 'Plain text documents', category: 'text' },
      { value: 'pdf', label: 'PDF Documents', description: 'Portable Document Format files', category: 'text' },
      { value: 'docx', label: 'Word Documents', description: 'Microsoft Word documents', category: 'text' },
      { value: 'doc', label: 'Word Documents (Legacy)', description: 'Legacy Microsoft Word documents', category: 'text' },
      { value: 'rtf', label: 'Rich Text Format', description: 'Rich text format documents', category: 'text' },
      { value: 'md', label: 'Markdown', description: 'Markdown formatted documents', category: 'text' },
      { value: 'html', label: 'HTML Files', description: 'Hypertext Markup Language files', category: 'text' },
      { value: 'xml', label: 'XML Files', description: 'Extensible Markup Language files', category: 'text' },
      { value: 'json', label: 'JSON Files', description: 'JavaScript Object Notation files', category: 'text' },
      { value: 'csv', label: 'CSV Files', description: 'Comma-separated values files', category: 'data' },
      { value: 'tsv', label: 'TSV Files', description: 'Tab-separated values files', category: 'data' },
      
      // Image documents
      { value: 'jpg', label: 'JPEG Images', description: 'Joint Photographic Experts Group images', category: 'image' },
      { value: 'jpeg', label: 'JPEG Images', description: 'Joint Photographic Experts Group images', category: 'image' },
      { value: 'png', label: 'PNG Images', description: 'Portable Network Graphics images', category: 'image' },
      { value: 'gif', label: 'GIF Images', description: 'Graphics Interchange Format images', category: 'image' },
      { value: 'bmp', label: 'BMP Images', description: 'Bitmap images', category: 'image' },
      { value: 'tiff', label: 'TIFF Images', description: 'Tagged Image File Format images', category: 'image' },
      { value: 'webp', label: 'WebP Images', description: 'WebP format images', category: 'image' },
      { value: 'svg', label: 'SVG Images', description: 'Scalable Vector Graphics images', category: 'image' },
      
      // Audio documents
      { value: 'mp3', label: 'MP3 Audio', description: 'MPEG Audio Layer III files', category: 'audio' },
      { value: 'wav', label: 'WAV Audio', description: 'Waveform Audio File Format files', category: 'audio' },
      { value: 'flac', label: 'FLAC Audio', description: 'Free Lossless Audio Codec files', category: 'audio' },
      { value: 'aac', label: 'AAC Audio', description: 'Advanced Audio Coding files', category: 'audio' },
      { value: 'ogg', label: 'OGG Audio', description: 'Ogg Vorbis audio files', category: 'audio' },
      { value: 'm4a', label: 'M4A Audio', description: 'MPEG-4 Audio files', category: 'audio' },
      
      // Video documents
      { value: 'mp4', label: 'MP4 Video', description: 'MPEG-4 video files', category: 'video' },
      { value: 'avi', label: 'AVI Video', description: 'Audio Video Interleave files', category: 'video' },
      { value: 'mov', label: 'MOV Video', description: 'QuickTime Movie files', category: 'video' },
      { value: 'wmv', label: 'WMV Video', description: 'Windows Media Video files', category: 'video' },
      { value: 'flv', label: 'FLV Video', description: 'Flash Video files', category: 'video' },
      { value: 'webm', label: 'WebM Video', description: 'WebM video files', category: 'video' },
      { value: 'mkv', label: 'MKV Video', description: 'Matroska Video files', category: 'video' },
      
      // Archive documents
      { value: 'zip', label: 'ZIP Archives', description: 'ZIP compressed archives', category: 'archive' },
      { value: 'rar', label: 'RAR Archives', description: 'RAR compressed archives', category: 'archive' },
      { value: 'tar', label: 'TAR Archives', description: 'Tape Archive files', category: 'archive' },
      { value: 'gz', label: 'GZ Archives', description: 'Gzip compressed files', category: 'archive' },
      { value: 'bz2', label: 'BZ2 Archives', description: 'Bzip2 compressed files', category: 'archive' },
      { value: '7z', label: '7-Zip Archives', description: '7-Zip compressed archives', category: 'archive' },
      
      // Code documents
      { value: 'python', label: 'Python Files', description: 'Python source code files', category: 'code' },
      { value: 'javascript', label: 'JavaScript Files', description: 'JavaScript source code files', category: 'code' },
      { value: 'typescript', label: 'TypeScript Files', description: 'TypeScript source code files', category: 'code' },
      { value: 'java', label: 'Java Files', description: 'Java source code files', category: 'code' },
      { value: 'cpp', label: 'C++ Files', description: 'C++ source code files', category: 'code' },
      { value: 'c', label: 'C Files', description: 'C source code files', category: 'code' },
      { value: 'csharp', label: 'C# Files', description: 'C# source code files', category: 'code' },
      { value: 'php', label: 'PHP Files', description: 'PHP source code files', category: 'code' },
      { value: 'ruby', label: 'Ruby Files', description: 'Ruby source code files', category: 'code' },
      { value: 'go', label: 'Go Files', description: 'Go source code files', category: 'code' },
      { value: 'rust', label: 'Rust Files', description: 'Rust source code files', category: 'code' },
      { value: 'swift', label: 'Swift Files', description: 'Swift source code files', category: 'code' },
      { value: 'kotlin', label: 'Kotlin Files', description: 'Kotlin source code files', category: 'code' },
      { value: 'scala', label: 'Scala Files', description: 'Scala source code files', category: 'code' },
      
      // Data documents
      { value: 'xlsx', label: 'Excel Files', description: 'Microsoft Excel spreadsheets', category: 'data' },
      { value: 'xls', label: 'Excel Files (Legacy)', description: 'Legacy Microsoft Excel spreadsheets', category: 'data' },
      { value: 'database', label: 'Database Files', description: 'Database files', category: 'data' },
      { value: 'sql', label: 'SQL Files', description: 'Structured Query Language files', category: 'data' },
      { value: 'yaml', label: 'YAML Files', description: 'YAML Ain\'t Markup Language files', category: 'data' },
      { value: 'yml', label: 'YML Files', description: 'YAML Ain\'t Markup Language files', category: 'data' },
      { value: 'toml', label: 'TOML Files', description: 'Tom\'s Obvious, Minimal Language files', category: 'data' },
      { value: 'ini', label: 'INI Files', description: 'Initialization files', category: 'data' },
      { value: 'conf', label: 'Config Files', description: 'Configuration files', category: 'data' },
      
      // Presentation documents
      { value: 'pptx', label: 'PowerPoint Files', description: 'Microsoft PowerPoint presentations', category: 'presentation' },
      { value: 'ppt', label: 'PowerPoint Files (Legacy)', description: 'Legacy Microsoft PowerPoint presentations', category: 'presentation' },
      { value: 'key', label: 'Keynote Files', description: 'Apple Keynote presentations', category: 'presentation' },
      { value: 'odp', label: 'OpenDocument Presentations', description: 'OpenDocument presentation files', category: 'presentation' },
    ];
  }

  /**
   * Get available AI providers
   */
  getAvailableAIProviders(): { value: string; label: string; description: string }[] {
    return [
      { value: 'openai', label: 'OpenAI', description: 'GPT-4, GPT-3.5-turbo, GPT-4-turbo' },
      { value: 'anthropic', label: 'Anthropic', description: 'Claude-3-sonnet, Claude-3-haiku, Claude-3-opus' },
      { value: 'google', label: 'Google AI', description: 'Gemini-1.5-pro, Gemini-1.5-flash, Gemini-2.0' },
      { value: 'cohere', label: 'Cohere', description: 'Command, Command-light, Command-nightly' },
      { value: 'mistral', label: 'Mistral', description: 'Mistral-large, Mistral-medium, Mistral-small' },
    ];
  }

  /**
   * Get available web search engines
   */
  getAvailableSearchEngines(): { value: string; label: string; description: string }[] {
    return [
      { value: 'google', label: 'Google Search', description: 'Google Custom Search API' },
      { value: 'bing', label: 'Bing Search', description: 'Microsoft Bing Search API' },
      { value: 'duckduckgo', label: 'DuckDuckGo', description: 'DuckDuckGo Search API (Free)' },
    ];
  }

  /**
   * Get available cloud storage providers
   */
  getAvailableCloudProviders(): { value: string; label: string; description: string }[] {
    return [
      { value: 'aws_s3', label: 'AWS S3', description: 'Amazon Simple Storage Service' },
      { value: 'google_cloud', label: 'Google Cloud Storage', description: 'Google Cloud Storage' },
      { value: 'azure_blob', label: 'Azure Blob Storage', description: 'Microsoft Azure Blob Storage' },
    ];
  }

  /**
   * Format confidence score for display
   */
  formatConfidenceScore(score: number): string {
    if (score >= 0.9) return 'Very High';
    if (score >= 0.8) return 'High';
    if (score >= 0.7) return 'Good';
    if (score >= 0.6) return 'Fair';
    if (score >= 0.5) return 'Low';
    return 'Very Low';
  }

  /**
   * Format processing time for display
   */
  formatProcessingTime(ms: number): string {
    if (ms < 1000) return `${ms.toFixed(0)}ms`;
    if (ms < 60000) return `${(ms / 1000).toFixed(1)}s`;
    return `${(ms / 60000).toFixed(1)}m`;
  }

  /**
   * Check if the Enhanced RAG service is available
   */
  async isServiceAvailable(): Promise<boolean> {
    try {
      const health = await this.getHealthStatus();
      return health.initialized;
    } catch (error) {
      console.error('Service availability check failed:', error);
      return false;
    }
  }

  /**
   * Get document type category
   */
  getDocumentTypeCategory(documentType: string): string {
    const docTypes = this.getAvailableDocumentTypes();
    const docType = docTypes.find(dt => dt.value === documentType);
    return docType?.category || 'unknown';
  }

  /**
   * Get document type label
   */
  getDocumentTypeLabel(documentType: string): string {
    const docTypes = this.getAvailableDocumentTypes();
    const docType = docTypes.find(dt => dt.value === documentType);
    return docType?.label || documentType;
  }

  /**
   * Get AI provider label
   */
  getAIProviderLabel(provider: string): string {
    const providers = this.getAvailableAIProviders();
    const providerInfo = providers.find(p => p.value === provider);
    return providerInfo?.label || provider;
  }

  /**
   * Get search engine label
   */
  getSearchEngineLabel(engine: string): string {
    const engines = this.getAvailableSearchEngines();
    const engineInfo = engines.find(e => e.value === engine);
    return engineInfo?.label || engine;
  }
}

// Export singleton instance
export const enhancedRagService = new EnhancedRAGService(); 