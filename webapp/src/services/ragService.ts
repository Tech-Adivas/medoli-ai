/**
 * RAG Service - Medical Knowledge Retrieval
 * Provides frontend integration with the Medical RAG system
 */

export interface RAGQueryRequest {
  query: string;
  specialty?: string;
  document_types?: string[];
  max_results?: number;
  similarity_threshold?: number;
  include_metadata?: boolean;
}

export interface RAGQueryResponse {
  query: string;
  response: string;
  confidence_score: number;
  sources_used: string[];
  processing_time_ms: number;
  retrieved_documents_count: number;
  metadata: Record<string, any>;
}

export interface RAGHealthStatus {
  initialized: boolean;
  vector_store_available: boolean;
  embedding_model_available: boolean;
  document_count: number;
  collections: string[];
}

export interface RAGStatistics {
  total_documents: number;
  collections: string[];
  services_available: {
    vector_store: boolean;
    embedding_model: boolean;
  };
}

export interface MedicalSpecialty {
  name: string;
  keywords: string[];
  description: string;
}

export interface DocumentType {
  value: string;
  label: string;
  description: string;
}

class RAGService {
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
   * Query medical knowledge using RAG
   */
  async queryMedicalKnowledge(request: RAGQueryRequest): Promise<RAGQueryResponse> {
    try {
      const response = await fetch(`${this.baseUrl}/api/rag/query`, {
        method: 'POST',
        headers: this.getHeaders(),
        body: JSON.stringify(request),
      });

      if (!response.ok) {
        throw new Error(`RAG query failed: ${response.statusText}`);
      }

      const data = await response.json();
      return data;
    } catch (error) {
      console.error('RAG query error:', error);
      throw error;
    }
  }

  /**
   * Get available medical specialties
   */
  async getAvailableSpecialties(): Promise<string[]> {
    try {
      const response = await fetch(`${this.baseUrl}/api/rag/specialties`, {
        method: 'GET',
        headers: this.getHeaders(),
      });

      if (!response.ok) {
        throw new Error(`Failed to get specialties: ${response.statusText}`);
      }

      const data = await response.json();
      return data.specialties || [];
    } catch (error) {
      console.error('Get specialties error:', error);
      throw error;
    }
  }

  /**
   * Get available document types
   */
  async getAvailableDocumentTypes(): Promise<string[]> {
    try {
      const response = await fetch(`${this.baseUrl}/api/rag/document-types`, {
        method: 'GET',
        headers: this.getHeaders(),
      });

      if (!response.ok) {
        throw new Error(`Failed to get document types: ${response.statusText}`);
      }

      const data = await response.json();
      return data.document_types || [];
    } catch (error) {
      console.error('Get document types error:', error);
      throw error;
    }
  }

  /**
   * Get RAG service health status
   */
  async getHealthStatus(): Promise<RAGHealthStatus> {
    try {
      const response = await fetch(`${this.baseUrl}/api/rag/health`, {
        method: 'GET',
        headers: this.getHeaders(),
      });

      if (!response.ok) {
        throw new Error(`Failed to get health status: ${response.statusText}`);
      }

      const data = await response.json();
      return data;
    } catch (error) {
      console.error('Get health status error:', error);
      
      // Development mode fallback
      if (process.env.NODE_ENV === 'development') {
        console.log('Using development fallback for RAG health status');
        return {
          initialized: true,
          vector_store_available: true,
          embedding_model_available: true,
          document_count: 1000,
          collections: ['mock-medical-docs', 'mock-clinical-guidelines']
        };
      }
      
      throw error;
    }
  }

  /**
   * Get RAG service statistics
   */
  async getStatistics(): Promise<RAGStatistics> {
    try {
      const response = await fetch(`${this.baseUrl}/api/rag/stats`, {
        method: 'GET',
        headers: this.getHeaders(),
      });

      if (!response.ok) {
        throw new Error(`Failed to get statistics: ${response.statusText}`);
      }

      const data = await response.json();
      return data;
    } catch (error) {
      console.error('Get statistics error:', error);
      throw error;
    }
  }

  /**
   * Enhanced medical query with automatic specialty detection
   */
  async enhancedMedicalQuery(
    query: string,
    options: {
      autoDetectSpecialty?: boolean;
      maxResults?: number;
      includeSources?: boolean;
    } = {}
  ): Promise<RAGQueryResponse> {
    try {
      const {
        autoDetectSpecialty = true,
        maxResults = 5,
        includeSources = true
      } = options;

      // Auto-detect specialty if enabled
      let specialty: string | undefined;
      if (autoDetectSpecialty) {
        specialty = this.detectSpecialty(query);
      }

      // Auto-detect document types based on query
      const documentTypes = this.detectDocumentTypes(query);

      const request: RAGQueryRequest = {
        query,
        specialty,
        document_types: documentTypes,
        max_results: maxResults,
        similarity_threshold: 0.7,
        include_metadata: includeSources
      };

      return await this.queryMedicalKnowledge(request);
    } catch (error) {
      console.error('Enhanced medical query error:', error);
      throw error;
    }
  }

  /**
   * Detect medical specialty from query
   */
  private detectSpecialty(query: string): string | undefined {
    const queryLower = query.toLowerCase();
    
    const specialtyKeywords: Record<string, string[]> = {
      'cardiology': ['heart', 'cardiac', 'cardiovascular', 'chest pain', 'arrhythmia', 'hypertension', 'blood pressure'],
      'neurology': ['brain', 'neurological', 'stroke', 'seizure', 'headache', 'migraine', 'nervous system'],
      'oncology': ['cancer', 'tumor', 'malignant', 'chemotherapy', 'radiation', 'oncology'],
      'pediatrics': ['child', 'pediatric', 'infant', 'adolescent', 'growth', 'baby', 'kid'],
      'emergency': ['emergency', 'urgent', 'critical', 'trauma', 'acute', 'immediate'],
      'psychiatry': ['mental', 'psychiatric', 'depression', 'anxiety', 'mood', 'psychology'],
      'surgery': ['surgical', 'operation', 'procedure', 'postoperative', 'wound', 'surgery'],
      'radiology': ['imaging', 'x-ray', 'mri', 'ct', 'ultrasound', 'scan', 'radiology']
    };

    for (const [specialty, keywords] of Object.entries(specialtyKeywords)) {
      if (keywords.some(keyword => queryLower.includes(keyword))) {
        return specialty;
      }
    }

    return undefined;
  }

  /**
   * Detect document types from query
   */
  private detectDocumentTypes(query: string): string[] {
    const queryLower = query.toLowerCase();
    const documentTypes: string[] = [];

    // Clinical guidelines
    if (queryLower.includes('guideline') || queryLower.includes('protocol') || queryLower.includes('standard')) {
      documentTypes.push('clinical_guideline');
    }

    // Drug information
    if (queryLower.includes('drug') || queryLower.includes('medication') || queryLower.includes('medicine') || 
        queryLower.includes('pill') || queryLower.includes('prescription')) {
      documentTypes.push('drug_information');
    }

    // Disease information
    if (queryLower.includes('disease') || queryLower.includes('condition') || queryLower.includes('syndrome') ||
        queryLower.includes('disorder') || queryLower.includes('illness')) {
      documentTypes.push('disease_encyclopedia');
    }

    // Symptom information
    if (queryLower.includes('symptom') || queryLower.includes('sign') || queryLower.includes('pain') ||
        queryLower.includes('ache') || queryLower.includes('discomfort')) {
      documentTypes.push('symptom_guide');
    }

    // Treatment information
    if (queryLower.includes('treatment') || queryLower.includes('therapy') || queryLower.includes('cure') ||
        queryLower.includes('management') || queryLower.includes('intervention')) {
      documentTypes.push('treatment_protocol');
    }

    // If no specific types detected, return all types
    if (documentTypes.length === 0) {
      return ['clinical_guideline', 'drug_information', 'disease_encyclopedia', 'symptom_guide', 'treatment_protocol'];
    }

    return documentTypes;
  }

  /**
   * Get medical specialties with descriptions
   */
  getMedicalSpecialties(): MedicalSpecialty[] {
    return [
      {
        name: 'cardiology',
        keywords: ['heart', 'cardiac', 'cardiovascular', 'chest pain', 'arrhythmia'],
        description: 'Heart and cardiovascular system disorders'
      },
      {
        name: 'neurology',
        keywords: ['brain', 'neurological', 'stroke', 'seizure', 'headache'],
        description: 'Nervous system and brain disorders'
      },
      {
        name: 'oncology',
        keywords: ['cancer', 'tumor', 'malignant', 'chemotherapy', 'radiation'],
        description: 'Cancer and tumor treatment'
      },
      {
        name: 'pediatrics',
        keywords: ['child', 'pediatric', 'infant', 'adolescent', 'growth'],
        description: 'Child and adolescent medicine'
      },
      {
        name: 'emergency',
        keywords: ['emergency', 'urgent', 'critical', 'trauma', 'acute'],
        description: 'Emergency and critical care'
      },
      {
        name: 'psychiatry',
        keywords: ['mental', 'psychiatric', 'depression', 'anxiety', 'mood'],
        description: 'Mental health and psychiatric disorders'
      },
      {
        name: 'surgery',
        keywords: ['surgical', 'operation', 'procedure', 'postoperative', 'wound'],
        description: 'Surgical procedures and interventions'
      },
      {
        name: 'radiology',
        keywords: ['imaging', 'x-ray', 'mri', 'ct', 'ultrasound', 'scan'],
        description: 'Medical imaging and diagnostic radiology'
      }
    ];
  }

  /**
   * Get document types with descriptions
   */
  getDocumentTypes(): DocumentType[] {
    return [
      {
        value: 'clinical_guideline',
        label: 'Clinical Guidelines',
        description: 'Evidence-based clinical practice guidelines'
      },
      {
        value: 'drug_information',
        label: 'Drug Information',
        description: 'Medication details, dosages, and side effects'
      },
      {
        value: 'disease_encyclopedia',
        label: 'Disease Encyclopedia',
        description: 'Comprehensive disease information and descriptions'
      },
      {
        value: 'symptom_guide',
        label: 'Symptom Guide',
        description: 'Symptom identification and evaluation guides'
      },
      {
        value: 'treatment_protocol',
        label: 'Treatment Protocols',
        description: 'Treatment procedures and protocols'
      }
    ];
  }

  /**
   * Format confidence score for display
   */
  formatConfidenceScore(score: number): string {
    if (score >= 0.9) return 'Very High';
    if (score >= 0.8) return 'High';
    if (score >= 0.7) return 'Moderate';
    if (score >= 0.6) return 'Low';
    return 'Very Low';
  }

  /**
   * Format processing time for display
   */
  formatProcessingTime(ms: number): string {
    if (ms < 1000) return `${ms.toFixed(0)}ms`;
    return `${(ms / 1000).toFixed(2)}s`;
  }

  /**
   * Check if RAG service is available
   */
  async isServiceAvailable(): Promise<boolean> {
    try {
      const health = await this.getHealthStatus();
      return health.initialized && health.vector_store_available && health.embedding_model_available;
    } catch (error) {
      console.error('Service availability check failed:', error);
      return false;
    }
  }
}

// Export singleton instance
export const ragService = new RAGService();
export default ragService; 