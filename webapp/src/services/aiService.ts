import { AIResponse, User } from '../types';

const API_BASE_URL = (window as any).__REACT_APP_API_URL__ || 'http://localhost:8000';

// Mock user for development
const MOCK_USER: User = {
  id: 'demo-user-123',
  username: 'demo',
  email: 'demo@medora.ai',
  fullName: 'Demo User',
  role: 'Patient',
  preferredLanguage: 'en',
  createdAt: new Date(),
};

// Mock AI responses for development
const MOCK_AI_RESPONSES = {
  greeting: "Hello! I'm Medora, your AI healthcare assistant. How can I help you today?",
  symptoms: "I understand you're experiencing symptoms. Let me help you analyze them. Please describe your symptoms in detail.",
  general: "I'm here to help with your healthcare questions. What would you like to know?",
};

export class AIService {
  private async makeRequest(endpoint: string, options: RequestInit = {}): Promise<any> {
    const token = localStorage.getItem('authToken');
    const headers: Record<string, string> = {
      'Content-Type': 'application/json',
      ...(options.headers as Record<string, string> || {}),
    };

    if (token) {
      headers.Authorization = `Bearer ${token}`;
    }

    try {
      const response = await fetch(`${API_BASE_URL}${endpoint}`, {
        ...options,
        headers,
      });

      if (!response.ok) {
        throw new Error(`API request failed: ${response.statusText}`);
      }

      return response.json();
    } catch (error) {
      // Fallback to mock responses when backend is not available
      console.warn('Backend not available, using mock responses:', error);
      return this.getMockResponse(endpoint, options);
    }
  }

  private getMockResponse(endpoint: string, options: RequestInit): any {
    const body = options.body ? JSON.parse(options.body as string) : {};
    
    switch (endpoint) {
      case '/auth/login':
        if (body.email === 'demo@medora.ai' && body.password === 'demo123') {
          return {
            access_token: 'mock-token-123',
            user: MOCK_USER,
          };
        }
        throw new Error('Invalid credentials');
      
      case '/conversation/chat':
        return {
          response: MOCK_AI_RESPONSES.general,
          confidence: 0.95,
          intent: 'general_question',
        };
      
      case '/user/profile':
        return MOCK_USER;
      
      default:
        return { message: 'Mock response for development' };
    }
  }

  async sendMessage(message: string, language: string): Promise<AIResponse> {
    return this.makeRequest('/conversation/chat', {
      method: 'POST',
      body: JSON.stringify({
        message,
        language,
      }),
    });
  }

  async analyzeMedicalImage(imageData: string, imageType: string): Promise<any> {
    return this.makeRequest('/medical/analyze-image', {
      method: 'POST',
      body: JSON.stringify({
        image_data: imageData,
        image_type: imageType,
      }),
    });
  }

  async analyzeSymptoms(symptoms: string[], language: string): Promise<any> {
    return this.makeRequest('/medical/symptom-analysis', {
      method: 'POST',
      body: JSON.stringify({
        symptoms,
        language,
      }),
    });
  }

  async getNutritionSuggestions(preferences: any, language: string): Promise<any> {
    return this.makeRequest('/medical/nutrition-suggestions', {
      method: 'POST',
      body: JSON.stringify({
        preferences,
        language,
      }),
    });
  }

  async login(email: string, password: string): Promise<{ access_token: string; user: User }> {
    const response = await this.makeRequest('/auth/login', {
      method: 'POST',
      body: JSON.stringify({
        email,
        password,
      }),
    });

    localStorage.setItem('authToken', response.access_token);
    return response;
  }

  async register(userData: any): Promise<{ access_token: string; user: User }> {
    const response = await this.makeRequest('/auth/register', {
      method: 'POST',
      body: JSON.stringify(userData),
    });

    localStorage.setItem('authToken', response.access_token);
    return response;
  }

  async getUserProfile(token: string): Promise<User> {
    return this.makeRequest('/user/profile');
  }

  async logout(): Promise<void> {
    localStorage.removeItem('authToken');
  }
} 