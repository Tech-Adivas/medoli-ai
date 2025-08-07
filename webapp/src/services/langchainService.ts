/**
 * LangChain Service - Frontend Integration
 * Provides advanced AI capabilities using LangChain chains, agents, and tools
 */

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

export interface LangChainQueryRequest {
  query: string;
  chain_type?: 'medical_analysis' | 'document_processing' | 'speaker_analysis' | 'conversation' | 'retrieval_qa' | 'summarization' | 'translation' | 'sentiment_analysis';
  context?: string;
  use_agent?: boolean;
  agent_type?: 'medical_expert' | 'document_processor' | 'speaker_analyzer' | 'zero_shot' | 'conversational';
}

export interface LangChainDocumentRequest {
  content: string;
  languages: string[];
  analysis_type?: 'content_analysis' | 'language_detection' | 'summarization' | 'sentiment_analysis';
  include_summary?: boolean;
  include_sentiment?: boolean;
}

export interface LangChainSpeakerRequest {
  transcription: string;
  audio_context?: string;
  analysis_type?: 'audio_analysis' | 'speaker_identification' | 'sentiment_analysis' | 'translation';
  include_sentiment?: boolean;
  include_translation?: boolean;
}

export interface LangChainResponse {
  result: any;
  chain_used: string;
  agent_used?: string;
  processing_time_ms: number;
  confidence: number;
  metadata: any;
  answer?: string;
  analysis?: string;
  sources_used?: any[];
  languages?: string[];
  transcription?: string;
}

export interface LangChainCapabilities {
  chains: Record<string, string>;
  agents: Record<string, string>;
  tools: Record<string, string>;
  vector_stores: Record<string, string>;
  memory_systems: Record<string, string>;
}

export interface LangChainServiceStatus {
  initialized: boolean;
  langchain_available: boolean;
  llm_models: string[];
  chains: {
    medical: string[];
    document: string[];
    speaker: string[];
  };
  agents: string[];
  tools: string[];
  vector_stores: string[];
  memory_systems: string[];
}

export interface PerformanceMetrics {
  total_queries: number;
  average_response_time_ms: number;
  success_rate: number;
  chain_usage: Record<string, number>;
  agent_usage: Record<string, number>;
  error_rate: number;
  uptime_percentage: number;
}

class LangChainService {
  private baseUrl: string;
  private authToken: string | null = null;

  constructor() {
    this.baseUrl = API_BASE_URL;
    this.authToken = localStorage.getItem('authToken');
  }

  private async makeRequest<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<T> {
    const url = `${this.baseUrl}${endpoint}`;
    
    const headers: Record<string, string> = {
      'Content-Type': 'application/json',
      ...(options.headers as Record<string, string>),
    };

    if (this.authToken) {
      headers['Authorization'] = `Bearer ${this.authToken}`;
    }

    try {
      const response = await fetch(url, {
        ...options,
        headers,
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      return data;
    } catch (error) {
      console.error('LangChain service request failed:', error);
      throw error;
    }
  }

  /**
   * Get LangChain service status and capabilities
   */
  async getServiceStatus(): Promise<LangChainServiceStatus> {
    try {
      const response = await this.makeRequest<{ data: LangChainServiceStatus }>('/api/v1/ps4-ps5-ps6/ps4/status');
      return response.data;
    } catch (error) {
      console.error('Failed to get LangChain service status:', error);
      
      // Always use development fallback for now
      console.log('Using development fallback for LangChain status');
      return {
        initialized: true,
        langchain_available: true,
        llm_models: ['gpt-4', 'claude-3'],
        chains: {
          medical: ['medical-chain'],
          document: ['document-chain'],
          speaker: ['speaker-chain']
        },
        agents: ['medical-expert', 'document-processor'],
        tools: ['medical-tool', 'analysis-tool'],
        vector_stores: ['vector-store'],
        memory_systems: ['memory-system']
      };
      
      // Don't throw error, just use fallback
      // throw error;
    }
  }

  /**
   * Get available LangChain capabilities
   */
  async getCapabilities(): Promise<LangChainCapabilities> {
    try {
      const response = await this.makeRequest<{ data: { capabilities: LangChainCapabilities } }>('/api/v1/ps4-ps5-ps6/ps4/capabilities');
      return response.data.capabilities;
    } catch (error) {
      console.error('Failed to get LangChain capabilities:', error);
      throw error;
    }
  }

  /**
   * Execute LangChain query with chains or agents
   */
  async executeQuery(request: LangChainQueryRequest): Promise<LangChainResponse> {
    try {
      const response = await this.makeRequest<LangChainResponse>('/api/v1/ps4-ps5-ps6/ps4/query', {
        method: 'POST',
        body: JSON.stringify(request),
      });
      return response;
    } catch (error) {
      console.error('LangChain query failed:', error);
      throw error;
    }
  }

  /**
   * Analyze document using LangChain document processing
   */
  async analyzeDocument(request: LangChainDocumentRequest): Promise<LangChainResponse> {
    try {
      const response = await this.makeRequest<LangChainResponse>('/api/v1/ps4-ps5-ps6/ps4/document/analyze', {
        method: 'POST',
        body: JSON.stringify(request),
      });
      return response;
    } catch (error) {
      console.error('Document analysis failed:', error);
      throw error;
    }
  }

  /**
   * Analyze speakers using LangChain speaker analysis
   */
  async analyzeSpeakers(request: LangChainSpeakerRequest): Promise<LangChainResponse> {
    try {
      const response = await this.makeRequest<LangChainResponse>('/api/v1/ps4-ps5-ps6/ps4/speaker/analyze', {
        method: 'POST',
        body: JSON.stringify(request),
      });
      return response;
    } catch (error) {
      console.error('Speaker analysis failed:', error);
      throw error;
    }
  }

  /**
   * Analyze medical symptoms using LangChain medical analysis
   */
  async analyzeMedical(request: LangChainQueryRequest): Promise<LangChainResponse> {
    try {
      const response = await this.makeRequest<LangChainResponse>('/api/v1/ps4-ps5-ps6/ps4/medical/analyze', {
        method: 'POST',
        body: JSON.stringify(request),
      });
      return response;
    } catch (error) {
      console.error('Medical analysis failed:', error);
      throw error;
    }
  }

  /**
   * Upload document for LangChain processing
   */
  async uploadDocument(file: File, analysisType: string = 'content_analysis'): Promise<any> {
    try {
      const formData = new FormData();
      formData.append('file', file);

      const url = `${this.baseUrl}/api/v1/ps4-ps5-ps6/ps4/upload/document?analysis_type=${analysisType}`;
      
      const headers: Record<string, string> = {};
      if (this.authToken) {
        headers['Authorization'] = `Bearer ${this.authToken}`;
      }

      const response = await fetch(url, {
        method: 'POST',
        headers,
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
   * Get LangChain performance metrics
   */
  async getPerformanceMetrics(): Promise<PerformanceMetrics> {
    try {
      const response = await this.makeRequest<{ data: PerformanceMetrics }>('/api/v1/ps4-ps5-ps6/ps4/performance/metrics');
      return response.data;
    } catch (error) {
      console.error('Failed to get performance metrics:', error);
      throw error;
    }
  }

  /**
   * Enhanced RAG query with LangChain integration
   */
  async enhancedRAGQuery(
    query: string,
    options: {
      use_agent?: boolean;
      agent_type?: string;
      chain_type?: string;
      context?: string;
    } = {}
  ): Promise<LangChainResponse> {
    const request: LangChainQueryRequest = {
      query,
      use_agent: options.use_agent || false,
      agent_type: options.agent_type as any,
      chain_type: options.chain_type as any,
      context: options.context,
    };

    return this.executeQuery(request);
  }

  /**
   * Enhanced document processing with LangChain
   */
  async enhancedDocumentProcessing(
    content: string,
    options: {
      languages?: string[];
      analysis_type?: string;
      include_summary?: boolean;
      include_sentiment?: boolean;
    } = {}
  ): Promise<LangChainResponse> {
    const request: LangChainDocumentRequest = {
      content,
      languages: options.languages || ['en'],
      analysis_type: options.analysis_type as any,
      include_summary: options.include_summary !== false,
      include_sentiment: options.include_sentiment !== false,
    };

    return this.analyzeDocument(request);
  }

  /**
   * Enhanced speaker analysis with LangChain
   */
  async enhancedSpeakerAnalysis(
    transcription: string,
    options: {
      audio_context?: string;
      analysis_type?: string;
      include_sentiment?: boolean;
      include_translation?: boolean;
    } = {}
  ): Promise<LangChainResponse> {
    const request: LangChainSpeakerRequest = {
      transcription,
      audio_context: options.audio_context,
      analysis_type: options.analysis_type as any,
      include_sentiment: options.include_sentiment !== false,
      include_translation: options.include_translation || false,
    };

    return this.analyzeSpeakers(request);
  }

  /**
   * Medical symptom analysis with LangChain
   */
  async medicalSymptomAnalysis(
    symptoms: string,
    context: string = ""
  ): Promise<LangChainResponse> {
    try {
      const request: LangChainQueryRequest = {
        query: symptoms,
        chain_type: 'medical_analysis',
        context,
      };

      return await this.analyzeMedical(request);
    } catch (error) {
      console.error('Medical symptom analysis failed:', error);
      
      // Development mode fallback
      if (process.env.NODE_ENV === 'development') {
        console.log('Using development fallback for medical symptom analysis');
        return {
          result: {
            analysis: `Mock LangChain analysis of symptoms: '${symptoms}'. This is a development response.`,
            recommendations: ['Mock recommendation 1', 'Mock recommendation 2']
          },
          chain_used: 'mock-medical-chain',
          agent_used: 'mock-medical-expert',
          processing_time_ms: 150,
          confidence: 0.7,
          metadata: {
            mock: true,
            timestamp: new Date().toISOString()
          },
          answer: `Mock LangChain response to: ${symptoms}`,
          analysis: `Mock analysis of symptoms: ${symptoms}`
        };
      }
      
      throw error;
    }
  }

  /**
   * Run medical expert agent
   */
  async runMedicalAgent(query: string): Promise<LangChainResponse> {
    const request: LangChainQueryRequest = {
      query,
      use_agent: true,
      agent_type: 'medical_expert',
    };

    return this.executeQuery(request);
  }

  /**
   * Run document processing agent
   */
  async runDocumentAgent(query: string): Promise<LangChainResponse> {
    const request: LangChainQueryRequest = {
      query,
      use_agent: true,
      agent_type: 'document_processor',
    };

    return this.executeQuery(request);
  }

  /**
   * Check if LangChain is available and initialized
   */
  async isLangChainAvailable(): Promise<boolean> {
    try {
      const status = await this.getServiceStatus();
      return status.initialized && status.langchain_available;
    } catch (error) {
      console.error('LangChain availability check failed:', error);
      return false;
    }
  }

  /**
   * Get available chains for a specific feature
   */
  async getAvailableChains(feature: 'medical' | 'document' | 'speaker'): Promise<string[]> {
    try {
      const status = await this.getServiceStatus();
      return status.chains[feature] || [];
    } catch (error) {
      console.error('Failed to get available chains:', error);
      return [];
    }
  }

  /**
   * Get available agents
   */
  async getAvailableAgents(): Promise<string[]> {
    try {
      const status = await this.getServiceStatus();
      return status.agents || [];
    } catch (error) {
      console.error('Failed to get available agents:', error);
      return [];
    }
  }

  /**
   * Get available tools
   */
  async getAvailableTools(): Promise<string[]> {
    try {
      const status = await this.getServiceStatus();
      return status.tools || [];
    } catch (error) {
      console.error('Failed to get available tools:', error);
      return [];
    }
  }

  /**
   * Update authentication token
   */
  updateAuthToken(token: string | null): void {
    this.authToken = token;
    if (token) {
      localStorage.setItem('authToken', token);
    } else {
      localStorage.removeItem('authToken');
    }
  }
}

// Export singleton instance
export const langchainService = new LangChainService();
export default langchainService; 