import { AIResponse, User, MedicalAnalysis, MedGemmaAnalysisRequest, MedGemmaImageAnalysisRequest, MedGemmaHealthRiskRequest, MedicalRecordRequest, SymptomAnalysisRequest } from '../types';
import { ChatRequest, MedicalAnalysisRequest } from './websocketService';

const API_BASE_URL = (window as any).__REACT_APP_API_URL__ || 'http://localhost:8000';

// Mock user for development
const MOCK_USER: User = {
  id: 'demo-user-123',
  username: 'demo',
  email: 'demo@example.com',
  fullName: 'Demo User',
  role: 'user',
  preferredLanguage: 'en',
  createdAt: new Date(),
};

export class AIService {
  private static instance: AIService;
  private user: User = MOCK_USER;

  private constructor() {}

  public static getInstance(): AIService {
    if (!AIService.instance) {
      AIService.instance = new AIService();
    }
    return AIService.instance;
  }

  public setUser(user: User) {
    this.user = user;
  }

  public async sendChatMessage(request: ChatRequest): Promise<AIResponse> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/v1/ps4-ps5-ps6/ps4/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          ...request,
          userId: this.user.id,
        }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('Failed to send chat message:', error);
      return {
        response: 'Failed to process your request. Please try again.',
        confidence: 0,
        intent: 'error',
      };
    }
  }

  public async analyzeMedicalText(request: MedicalAnalysisRequest): Promise<MedicalAnalysis> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/v1/ps4-ps5-ps6/ps4/analyze`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          ...request,
          userId: this.user.id,
        }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('Failed to analyze medical text:', error);
      return {
        id: 'error',
        imageType: 'none',
        analysisResult: null,
        aiExplanation: 'Failed to analyze the text. Please try again.',
        confidenceScore: 0,
        severityLevel: 'unknown',
        createdAt: new Date(),
      };
    }
  }

  public async analyzeSymptoms(request: SymptomAnalysisRequest): Promise<any> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/v1/ps4-ps5-ps6/ps4/symptoms`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          ...request,
          userId: this.user.id,
        }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('Failed to analyze symptoms:', error);
      return {
        symptoms: [],
        recommendations: [],
        timestamp: new Date(),
        metadata: {},
      };
    }
  }

  // MedGemma-specific methods
  public async getMedGemmaHealth(): Promise<any> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/v1/ps4-ps5-ps6/ps4/medgemma/health`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('Failed to get MedGemma health:', error);
      return {
        status: 'error',
        message: 'Failed to get MedGemma health status',
      };
    }
  }

  public async analyzeSymptomsWithMedGemma(request: MedGemmaAnalysisRequest): Promise<any> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/v1/ps4-ps5-ps6/ps4/medgemma/analyze-symptoms`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          ...request,
          userId: this.user.id,
        }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('Failed to analyze symptoms with MedGemma:', error);
      return {
        analysis: 'Failed to analyze symptoms',
        confidence: 0,
        followUpQuestions: [],
        relatedConditions: [],
      };
    }
  }

  public async analyzeMedicalImageWithMedGemma(request: MedGemmaImageAnalysisRequest): Promise<any> {
    try {
      const formData = new FormData();
      formData.append('image', request.image);
      formData.append('imageType', request.imageType);
      formData.append('description', request.description);
      formData.append('userId', this.user.id);
      if (request.options) {
        formData.append('options', JSON.stringify(request.options));
      }

      const response = await fetch(`${API_BASE_URL}/api/v1/ps4-ps5-ps6/ps4/medgemma/analyze-image`, {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('Failed to analyze medical image with MedGemma:', error);
      return {
        analysis: 'Failed to analyze image',
        confidence: 0,
        recommendations: [],
        requiresSpecialist: false,
      };
    }
  }

  public async predictHealthRisk(request: MedGemmaHealthRiskRequest): Promise<any> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/v1/ps4-ps5-ps6/ps4/medgemma/predict-risk`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          ...request,
          userId: this.user.id,
        }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('Failed to predict health risk:', error);
      return {
        risk: 'unknown',
        confidence: 0,
        factors: [],
      };
    }
  }

  public isMCPEnhanced(): boolean {
    return true; // This can be updated based on feature flags or configuration
  }

  // Medical Records methods
  public async getMedicalRecords(options?: { includeBlockchain?: boolean }): Promise<any> {
    try {
      const queryParams = options?.includeBlockchain ? '?includeBlockchain=true' : '';
      const response = await fetch(`${API_BASE_URL}/api/v1/ps4-ps5-ps6/ps4/medical-records${queryParams}`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${this.user.id}`,
        },
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('Failed to get medical records:', error);
      return {
        records: [],
        error: 'Failed to fetch medical records',
      };
    }
  }

  public async addMedicalRecord(request: MedicalRecordRequest): Promise<any> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/v1/ps4-ps5-ps6/ps4/medical-records`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          ...request,
          userId: this.user.id,
        }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('Failed to add medical record:', error);
      return {
        success: false,
        error: 'Failed to add medical record',
      };
    }
  }

  public async predictPatientDeterioration(patientData: any, vitals: any[]): Promise<any> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/v1/ps4-ps5-ps6/ps4/predict-deterioration`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          patientData,
          vitals,
          userId: this.user.id,
        }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('Failed to predict patient deterioration:', error);
      return {
        success: false,
        error: 'Failed to predict patient deterioration',
      };
    }
  }

  public async getModelProviderStatus(): Promise<any> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/v1/ps4-ps5-ps6/ps4/model-status`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('Failed to get model provider status:', error);
      return {
        success: false,
        error: 'Failed to get model provider status',
      };
    }
  }

  // Additional methods required by unifiedServiceManager
  public async sendMessage(message: string, language?: string): Promise<any> {
    return this.sendChatMessage({ message, context: language || 'en' });
  }

  public async uploadFile(file: File, type: string): Promise<any> {
    try {
      console.log('Starting file upload:', { filename: file.name, type, size: file.size });
      
      const formData = new FormData();
      formData.append('file', file);
      formData.append('type', type);
      formData.append('userId', this.user.id);

      console.log('Uploading to:', `${API_BASE_URL}/api/v1/ps4-ps5-ps6/ps4/upload`);

      const response = await fetch(`${API_BASE_URL}/api/v1/ps4-ps5-ps6/ps4/upload`, {
        method: 'POST',
        body: formData,
      });

      console.log('Upload response status:', response.status, response.statusText);

      if (!response.ok) {
        const errorText = await response.text();
        console.error('Upload failed:', { status: response.status, error: errorText });
        throw new Error(`HTTP error! status: ${response.status}, response: ${errorText}`);
      }

      const result = await response.json();
      console.log('Upload successful:', result);
      return result;
    } catch (error) {
      console.error('Failed to upload file:', error);
      return {
        success: false,
        error: error instanceof Error ? error.message : 'Failed to upload file',
      };
    }
  }
}

// Export both the class and the singleton instance
export const aiService = AIService.getInstance();