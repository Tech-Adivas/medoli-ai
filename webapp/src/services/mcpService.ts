/**
 * MCP (Model Context Protocol) Service Integration
 * Integrates new advanced backend capabilities with existing frontend
 */

import { AIResponse, MedicalAnalysis, User } from '../types';

interface MCPProvider {
  name: string;
  endpoint: string;
  apiKey?: string;
  priority: number;
  capabilities: string[];
  status: 'online' | 'offline' | 'error';
  responseTime?: number;
  accuracy?: number;
}

interface MCPEnsembleConfig {
  strategy: 'consensus' | 'weighted' | 'fastest' | 'best_accuracy';
  minProviders: number;
  maxProviders: number;
  timeout: number;
  retryAttempts: number;
}

interface MCPResponse {
  provider: string;
  response: any;
  confidence: number;
  responseTime: number;
  timestamp: string;
}

interface MCPEnsembleResult {
  finalResponse: any;
  confidence: number;
  providersUsed: string[];
  strategy: string;
  consensusLevel: number;
  responses: MCPResponse[];
}

export interface NLPEntity {
  text: string;
  type: string;
  confidence: number;
}

export interface NLPSentiment {
  sentiment: 'positive' | 'negative' | 'neutral';
  score: number;
}

export interface NLPAnalysis {
  entities: NLPEntity[];
  sentiment: NLPSentiment;
  summary: string;
  keyPhrases: string[];
}

export interface PredictiveAnalysisResult {
  disease_type: string;
  risk_score: number;
  risk_level: string;
  recommendations: Array<{
    type: string;
    priority: string;
    recommendation: string;
    expected_impact?: string;
  }>;
  risk_breakdown: {
    modifiable_risks: Array<{
      factor: string;
      impact: string;
      modifiable: boolean;
    }>;
    non_modifiable_risks: Array<{
      factor: string;
      impact: string;
      modifiable: boolean;
    }>;
  };
  confidence: number;
}

export interface VoiceAnalysisResult {
  transcription: string;
  confidence: number;
  language: string;
  medical_entities: Array<{
    type: string;
    value: string;
    confidence: number;
  }>;
  speech_analysis: {
    speaking_rate: number;
    pitch_variation: number;
    health_indicators: Array<{
      type: string;
      severity: string;
      possible_causes: string[];
    }>;
  };
}

export interface BlockchainRecord {
  record_id: string;
  patient_id: string;
  record_type: string;
  data: any;
  timestamp: string;
  provider_id: string;
  consent_level: string;
  block_index: number;
  verification_hash: string;
}

class MCPService {
  private providers: Map<string, MCPProvider> = new Map();
  private ensembleConfig: MCPEnsembleConfig = {
    strategy: 'consensus',
    minProviders: 2,
    maxProviders: 4,
    timeout: 30000,
    retryAttempts: 3
  };

  constructor() {
    this.initializeProviders();
  }

  private initializeProviders(): void {
    // Medical AI Providers
    this.providers.set('medgemma', {
      name: 'MedGemma',
      endpoint: '/api/mcp/medgemma',
      priority: 1,
      capabilities: ['medical_analysis', 'symptom_analysis', 'drug_interaction', 'diagnosis'],
      status: 'online'
    });

    this.providers.set('openai', {
      name: 'OpenAI GPT-4',
      endpoint: '/api/mcp/openai',
      priority: 2,
      capabilities: ['general_medical', 'text_analysis', 'conversation', 'reasoning'],
      status: 'online'
    });

    this.providers.set('anthropic', {
      name: 'Anthropic Claude',
      endpoint: '/api/mcp/anthropic',
      priority: 3,
      capabilities: ['medical_reasoning', 'safety_analysis', 'ethical_guidance'],
      status: 'online'
    });

    this.providers.set('google', {
      name: 'Google Gemini',
      endpoint: '/api/mcp/google',
      priority: 4,
      capabilities: ['multimodal', 'image_analysis', 'medical_imaging'],
      status: 'online'
    });

    this.providers.set('cohere', {
      name: 'Cohere',
      endpoint: '/api/mcp/cohere',
      priority: 5,
      capabilities: ['text_analysis', 'classification', 'summarization'],
      status: 'online'
    });

    this.providers.set('mistral', {
      name: 'Mistral',
      endpoint: '/api/mcp/mistral',
      priority: 6,
      capabilities: ['reasoning', 'analysis', 'multilingual'],
      status: 'online'
    });
  }

  // Enhanced medical query with ensemble processing
  async medicalQuery(
    query: string,
    options: {
      ensembleMode?: boolean;
      preferredProviders?: string[];
      strategy?: MCPEnsembleConfig['strategy'];
      context?: any;
    } = {}
  ): Promise<MCPEnsembleResult | any> {
    if (options.ensembleMode) {
      return this.ensembleQuery('medical_analysis', query, options);
    }

    // Single provider query (fallback to MedGemma)
    const provider = options.preferredProviders?.[0] || 'medgemma';
    return this.singleProviderQuery(provider, 'medical_analysis', query, options.context);
  }

  // Comprehensive image analysis with multiple providers
  async imageAnalysis(
    imageData: string,
    analysisType: 'xray' | 'mri' | 'ct' | 'ultrasound' | 'pathology' | 'dermatology',
    options: {
      ensembleMode?: boolean;
      enhancedAnalysis?: boolean;
    } = {}
  ): Promise<any> {
    const providers = ['google', 'medgemma', 'openai'];
    
    if (options.ensembleMode) {
      return this.ensembleQuery('image_analysis', {
        image: imageData,
        type: analysisType,
        enhanced: options.enhancedAnalysis
      }, { preferredProviders: providers });
    }

    return this.singleProviderQuery('google', 'image_analysis', {
      image: imageData,
      type: analysisType
    });
  }

  // Voice analysis with real-time processing
  async voiceAnalysis(
    audioData: string,
    options: {
      language?: string;
      medicalContext?: boolean;
      realTime?: boolean;
    } = {}
  ): Promise<any> {
    const requestData = {
      audio: audioData,
      language: options.language || 'en',
      medical_context: options.medicalContext,
      real_time: options.realTime
    };

    if (options.realTime) {
      // Use WebSocket for real-time processing
      const { WebSocketService } = await import('./websocketService');
      const wsService = new WebSocketService({
        url: (window as any).__REACT_APP_WS_URL__ || 'ws://localhost:8000/api/v1/ps4-ps5-ps6/ps4/ws',
        reconnectAttempts: 5,
        reconnectDelay: 1000,
      });
      wsService.sendMessage({
        type: 'voice_input',
        data: requestData,
        timestamp: Date.now()
      });
      return { status: 'processing', realTime: true };
    }

    return this.singleProviderQuery('medgemma', 'voice_analysis', requestData);
  }

  // Predictive analytics with ensemble
  async predictiveAnalysis(
    healthData: any,
    predictionType: 'disease_risk' | 'treatment_outcome' | 'deterioration' | 'recovery',
    options: {
      timeframe?: string;
      ensembleMode?: boolean;
    } = {}
  ): Promise<any> {
    const requestData = {
      health_data: healthData,
      prediction_type: predictionType,
      timeframe: options.timeframe || '30_days'
    };

    if (options.ensembleMode) {
      return this.ensembleQuery('predictive_analysis', requestData, {
        preferredProviders: ['medgemma', 'openai', 'anthropic']
      });
    }

    return this.singleProviderQuery('medgemma', 'predictive_analysis', requestData);
  }

  // Blockchain medical records
  async blockchainRecords(
    action: 'store' | 'retrieve' | 'verify' | 'consent',
    data: any
  ): Promise<any> {
    return this.makeRequest('/api/mcp/blockchain', {
      action,
      data,
      timestamp: new Date().toISOString()
    });
  }

  // NLP analysis with multiple providers
  async nlpAnalysis(
    text: string,
    analysisType: 'entities' | 'sentiment' | 'summary' | 'classification',
    options: {
      medicalContext?: boolean;
      language?: string;
    } = {}
  ): Promise<any> {
    const requestData = {
      text,
      analysis_type: analysisType,
      medical_context: options.medicalContext,
      language: options.language || 'en'
    };

    return this.ensembleQuery('nlp_analysis', requestData, {
      preferredProviders: ['openai', 'cohere', 'anthropic']
    });
  }

  // IoT and wearable integration
  async iotIntegration(
    deviceType: string,
    data: any,
    analysis: boolean = true
  ): Promise<any> {
    const requestData = {
      device_type: deviceType,
      data,
      analysis_requested: analysis,
      timestamp: new Date().toISOString()
    };

    return this.singleProviderQuery('medgemma', 'iot_analysis', requestData);
  }

  // Ensemble query processing
  private async ensembleQuery(
    queryType: string,
    queryData: any,
    options: {
      preferredProviders?: string[];
      strategy?: MCPEnsembleConfig['strategy'];
    } = {}
  ): Promise<MCPEnsembleResult> {
    const strategy = options.strategy || this.ensembleConfig.strategy;
    const providers = this.selectProviders(queryType, options.preferredProviders);
    
    const responses: MCPResponse[] = [];
    const promises = providers.map(async (providerName) => {
      const startTime = Date.now();
      try {
        const response = await this.singleProviderQuery(providerName, queryType, queryData);
        const responseTime = Date.now() - startTime;
        
        return {
          provider: providerName,
          response,
          confidence: response.confidence || 0.8,
          responseTime,
          timestamp: new Date().toISOString()
        };
      } catch (error) {
        console.error(`Provider ${providerName} failed:`, error);
        return null;
      }
    });

    const results = await Promise.allSettled(promises);
    results.forEach((result, index) => {
      if (result.status === 'fulfilled' && result.value) {
        responses.push(result.value);
      }
    });

    return this.processEnsembleResponses(responses, strategy);
  }

  // Single provider query
  private async singleProviderQuery(
    providerName: string,
    queryType: string,
    queryData: any,
    context?: any
  ): Promise<any> {
    const provider = this.providers.get(providerName);
    if (!provider) {
      throw new Error(`Provider ${providerName} not found`);
    }

    const requestData = {
      type: queryType,
      data: queryData,
      context,
      provider: providerName
    };

    return this.makeRequest(provider.endpoint, requestData);
  }

  // Process ensemble responses
  private processEnsembleResponses(
    responses: MCPResponse[],
    strategy: MCPEnsembleConfig['strategy']
  ): MCPEnsembleResult {
    if (responses.length === 0) {
      throw new Error('No valid responses from providers');
    }

    let finalResponse: any;
    let confidence: number;
    let consensusLevel: number;

    switch (strategy) {
      case 'consensus':
        ({ response: finalResponse, confidence, consensusLevel } = this.calculateConsensus(responses));
        break;
      case 'weighted':
        ({ response: finalResponse, confidence } = this.calculateWeightedResponse(responses));
        consensusLevel = confidence;
        break;
      case 'fastest':
        const fastest = responses.reduce((prev, current) => 
          prev.responseTime < current.responseTime ? prev : current
        );
        finalResponse = fastest.response;
        confidence = fastest.confidence;
        consensusLevel = 1.0;
        break;
      case 'best_accuracy':
        const mostAccurate = responses.reduce((prev, current) => 
          prev.confidence > current.confidence ? prev : current
        );
        finalResponse = mostAccurate.response;
        confidence = mostAccurate.confidence;
        consensusLevel = 1.0;
        break;
      default:
        finalResponse = responses[0].response;
        confidence = responses[0].confidence;
        consensusLevel = 1.0;
    }

    return {
      finalResponse,
      confidence,
      providersUsed: responses.map(r => r.provider),
      strategy,
      consensusLevel,
      responses
    };
  }

  // Calculate consensus from multiple responses
  private calculateConsensus(responses: MCPResponse[]): {
    response: any;
    confidence: number;
    consensusLevel: number;
  } {
    // Simplified consensus algorithm
    const weights = responses.map(r => r.confidence);
    const totalWeight = weights.reduce((sum, w) => sum + w, 0);
    
    // For medical responses, combine key fields
    const combinedResponse = {
      analysis: this.combineTextFields(responses.map(r => r.response.analysis)),
      recommendations: this.combineArrayFields(responses.map(r => r.response.recommendations)),
      confidence: totalWeight / responses.length,
      risk_level: this.getMostFrequent(responses.map(r => r.response.risk_level)),
      consensus_providers: responses.map(r => r.provider)
    };

    const consensusLevel = this.calculateConsensusLevel(responses);
    
    return {
      response: combinedResponse,
      confidence: totalWeight / responses.length,
      consensusLevel
    };
  }

  // Calculate weighted response
  private calculateWeightedResponse(responses: MCPResponse[]): {
    response: any;
    confidence: number;
  } {
    const totalWeight = responses.reduce((sum, r) => sum + r.confidence, 0);
    
    // Weight responses by confidence
    const weightedResponse = responses.reduce((acc: { confidence?: number }, r) => {
      const weight = r.confidence / totalWeight;
      // Combine weighted responses (simplified) - FIXED: Added proper typing for acc - COMPILATION TRIGGER
      return {
        ...acc,
        confidence: (acc.confidence || 0) + (r.confidence * weight)
      };
    }, {} as { confidence?: number });

    return {
      response: weightedResponse,
      confidence: totalWeight / responses.length
    };
  }

  // Helper methods
  private selectProviders(queryType: string, preferredProviders?: string[]): string[] {
    let candidates: string[];
    
    if (preferredProviders) {
      candidates = preferredProviders;
    } else {
      candidates = Array.from(this.providers.keys()).filter(name => {
        const provider = this.providers.get(name)!;
        return provider.status === 'online' && 
               provider.capabilities.some(cap => cap.includes(queryType.split('_')[0]));
      });
    }

    // Sort by priority and select top providers
    return candidates
      .sort((a, b) => this.providers.get(a)!.priority - this.providers.get(b)!.priority)
      .slice(0, this.ensembleConfig.maxProviders);
  }

  private calculateConsensusLevel(responses: MCPResponse[]): number {
    // Simple consensus calculation based on response similarity
    // In a real implementation, this would be more sophisticated
    return responses.length > 1 ? 0.8 : 1.0;
  }

  private combineTextFields(texts: string[]): string {
    // Combine text responses intelligently
    return texts.filter(t => t).join(' | ');
  }

  private combineArrayFields(arrays: any[][]): any[] {
    // Combine array responses
    const combined = arrays.flat().filter(item => item);
    return Array.from(new Set(combined)) as any[]; // Remove duplicates - use Array.from instead of spread - FIXED - COMPILATION TRIGGER
  }

  private getMostFrequent(items: any[]): any {
    const counts = items.reduce((acc, item) => {
      acc[item] = (acc[item] || 0) + 1;
      return acc;
    }, {});
    
    return Object.keys(counts).reduce((a, b) => counts[a] > counts[b] ? a : b);
  }

  // HTTP request helper
  private async makeRequest(endpoint: string, data: any): Promise<any> {
    try {
      const response = await fetch(endpoint, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('authToken') || ''}`
        },
        body: JSON.stringify(data)
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error(`Request to ${endpoint} failed:`, error);
      throw error;
    }
  }

  // Provider management
  getProviderStatus(): Map<string, MCPProvider> {
    return new Map(this.providers);
  }

  updateProviderStatus(providerName: string, status: MCPProvider['status']): void {
    const provider = this.providers.get(providerName);
    if (provider) {
      provider.status = status;
    }
  }

  setEnsembleConfig(config: Partial<MCPEnsembleConfig>): void {
    this.ensembleConfig = { ...this.ensembleConfig, ...config };
  }

  getEnsembleConfig(): MCPEnsembleConfig {
    return { ...this.ensembleConfig };
  }
}

export const mcpService = new MCPService();
export default mcpService; 