import { AIResponse, User, MedicalAnalysis } from '../types';
import { WebSocketService, ChatRequest, MedicalAnalysisRequest, SymptomAnalysisRequest } from './websocketService';

const API_BASE_URL = (window as any).__REACT_APP_API_URL__ || 'http://localhost:8000';
const WS_BASE_URL = (window as any).__REACT_APP_WS_URL__ || 'ws://localhost:8000/ws';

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
  private baseUrl: string;
  private wsService: WebSocketService;
  private useWebSocket: boolean = false;
  private isConnected: boolean = false;

  constructor() {
    this.baseUrl = process.env.REACT_APP_API_URL || 'http://localhost:8000';
    this.wsService = new WebSocketService();
    this.initializeWebSocket();
  }

  private initializeWebSocket() {
    try {
      this.wsService.onConnect(() => {
        this.useWebSocket = true;
        this.isConnected = true;
        console.log('WebSocket connected for AI service');
      });

      this.wsService.onDisconnect(() => {
        this.useWebSocket = false;
        this.isConnected = false;
        console.log('WebSocket disconnected, falling back to HTTP');
      });

      this.wsService.onMessage((message) => {
        try {
          this.handleWebSocketMessage(message);
        } catch (error) {
          console.error('Error handling WebSocket message:', error);
        }
      });

      this.wsService.connect();
    } catch (error) {
      console.error('Error initializing WebSocket:', error);
      this.useWebSocket = false;
    }
  }

  private handleWebSocketMessage(message: any) {
    try {
      switch (message.type) {
        case 'chat_response':
          // Handle chat response
          break;
        case 'stream_chat':
          // Handle streaming chat
          break;
        case 'error':
          console.error('WebSocket error message:', message.error);
          break;
        default:
          console.log('Unknown WebSocket message type:', message.type);
      }
    } catch (error) {
      console.error('Error processing WebSocket message:', error);
    }
  }

  async sendMessage(message: string, language: string = 'en'): Promise<string> {
    try {
      if (this.useWebSocket && this.isConnected) {
        return this.sendMessageViaWebSocket(message, language);
      } else {
        return this.sendMessageViaHTTP(message, language);
      }
    } catch (error) {
      console.error('Error sending message:', error);
      // Fallback to HTTP if WebSocket fails
      return this.sendMessageViaHTTP(message, language);
    }
  }

  private async sendMessageViaWebSocket(message: string, language: string): Promise<string> {
    return new Promise((resolve, reject) => {
      try {
        const messageId = Date.now().toString();
        const payload = {
          type: 'chat',
          messageId,
          content: message,
          language
        };

        this.wsService.sendMessage(payload);
        
        // Set a timeout for the response
        const timeout = setTimeout(() => {
          reject(new Error('WebSocket response timeout'));
        }, 30000);

        // Listen for the response
        const handleResponse = (response: any) => {
          if (response.messageId === messageId) {
            clearTimeout(timeout);
            resolve(response.content || 'No response received');
          }
        };

        this.wsService.onMessage(handleResponse);
      } catch (error) {
        reject(error);
      }
    });
  }

  private async sendMessageViaHTTP(message: string, language: string): Promise<string> {
    try {
      const response = await fetch(`${this.baseUrl}/api/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          message,
          language
        }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      return data.response || 'No response received';
    } catch (error) {
      console.error('HTTP request failed:', error);
      
      // Development mode fallback
      if (process.env.NODE_ENV === 'development') {
        console.log('Using development fallback response');
        return `I'm in development mode and the backend is not available. You said: "${message}". This is a fallback response.`;
      }
      
      throw error;
    }
  }

  async uploadFile(file: File, fileType: string): Promise<{ analysis: MedicalAnalysis }> {
    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('file_type', fileType);

      const response = await fetch(`${this.baseUrl}/api/upload`, {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        throw new Error(`Upload failed! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('File upload failed:', error);
      
      // Development mode fallback
      if (process.env.NODE_ENV === 'development') {
        console.log('Using development fallback for file upload');
        return {
          analysis: {
            id: 'dev-fallback',
            imageType: fileType,
            analysisResult: { message: 'Development mode analysis' },
            aiExplanation: `Development mode: I've analyzed your ${fileType} file. This is a fallback response since the backend is not available.`,
            confidenceScore: 0.95,
            severityLevel: 'normal',
            createdAt: new Date(),
          }
        };
      }
      
      throw error;
    }
  }

  async login(email: string, password: string): Promise<{ user: User }> {
    try {
      const response = await fetch(`${this.baseUrl}/api/auth/login`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ email, password }),
      });

      if (!response.ok) {
        throw new Error('Login failed');
      }

      const data = await response.json();
      
      // Store token if provided
      if (data.token) {
        localStorage.setItem('authToken', data.token);
      }
      
      return data;
    } catch (error) {
      console.error('Login failed:', error);
      throw error;
    }
  }

  async getUserProfile(token: string): Promise<User> {
    try {
      const response = await fetch(`${this.baseUrl}/api/auth/profile`, {
        method: 'GET',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
      });

      if (!response.ok) {
        throw new Error('Failed to get user profile');
      }

      return await response.json();
    } catch (error) {
      console.error('Get user profile failed:', error);
      // Return mock user for development
      return MOCK_USER;
    }
  }

  logout(): void {
    try {
      localStorage.removeItem('authToken');
      this.isConnected = false;
    } catch (error) {
      console.error('Logout error:', error);
    }
  }

  async reconnectWebSocket(): Promise<void> {
    try {
      this.wsService.disconnect();
      await new Promise(resolve => setTimeout(resolve, 1000));
      this.wsService.connect();
    } catch (error) {
      console.error('WebSocket reconnection failed:', error);
      throw error;
    }
  }

  getConnectionStatus(): { isConnected: boolean; useWebSocket: boolean } {
    return {
      isConnected: this.isConnected,
      useWebSocket: this.useWebSocket
    };
  }
} 