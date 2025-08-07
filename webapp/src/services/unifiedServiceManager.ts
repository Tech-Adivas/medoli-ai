import { AIService, aiService } from './aiService';
import { WebSocketService } from './websocketService';
import { ConversationService } from './conversationService';
import { VoiceService } from './voiceService';
import { langchainService } from './langchainService';
import { SymptomAnalysisRequest } from '../types';

export interface ServiceStatus {
  ai: boolean;
  websocket: boolean;
  conversation: boolean;
  voice: boolean;
  langchain: boolean;
  [key: string]: boolean;
}

class UnifiedServiceManager {
  private static instance: UnifiedServiceManager;
  private aiService: AIService;
  private wsService: WebSocketService;
  private conversationService: ConversationService;
  private voiceService: VoiceService;
  private langchainService: any;
  private isInitialized = false;

  public status: ServiceStatus = {
    ai: false,
    websocket: false,
    conversation: false,
    voice: false,
    langchain: false,
  };

  private constructor() {
    // Initialize with singleton instances
    this.aiService = aiService;
    this.wsService = new WebSocketService({
      url: (window as any).__REACT_APP_WS_URL__ || 'ws://localhost:8000/api/v1/ps4-ps5-ps6/ps4/ws',
      reconnectAttempts: 5,
      reconnectDelay: 1000,
    });
    this.conversationService = new ConversationService();
    this.voiceService = new VoiceService();
    this.langchainService = langchainService;
  }

  public static getInstance(): UnifiedServiceManager {
    if (!UnifiedServiceManager.instance) {
      UnifiedServiceManager.instance = new UnifiedServiceManager();
    }
    return UnifiedServiceManager.instance;
  }

  public async initialize(): Promise<void> {
    if (this.isInitialized) {
      return;
    }

    try {
      await this.initializeAIService();
      await this.initializeWebSocketService();
      await this.initializeConversationService();
      await this.initializeVoiceService();
      await this.initializeLangchainService();

      this.isInitialized = true;
      console.log('All services initialized:', this.status);
    } catch (error) {
      console.error('Failed to initialize services:', error);
      throw error;
    }
  }

  private async initializeAIService(): Promise<void> {
    try {
      // AI service is already initialized via singleton
      this.status.ai = true;
    } catch (error) {
      console.error('Failed to initialize AI service:', error);
      this.status.ai = false;
    }
  }

  private async initializeWebSocketService(): Promise<void> {
    try {
      await this.wsService.connect();
      this.status.websocket = this.wsService.isConnected();

      this.wsService.onConnect(() => {
        this.status.websocket = true;
        console.log('WebSocket connected');
      });

      this.wsService.onDisconnect(() => {
        this.status.websocket = false;
        console.log('WebSocket disconnected');
      });
    } catch (error) {
      console.error('Failed to initialize WebSocket service:', error);
      this.status.websocket = false;
    }
  }

  private async initializeConversationService(): Promise<void> {
    try {
      // Conversation service is ready
      this.status.conversation = true;
    } catch (error) {
      console.error('Failed to initialize conversation service:', error);
      this.status.conversation = false;
    }
  }

  private async initializeVoiceService(): Promise<void> {
    try {
      // Voice service is ready
      this.status.voice = true;
    } catch (error) {
      console.error('Failed to initialize voice service:', error);
      this.status.voice = false;
    }
  }

  private async initializeLangchainService(): Promise<void> {
    try {
      const status = await this.langchainService.getServiceStatus();
      this.status.langchain = status.langchain_available;
    } catch (error) {
      console.error('Failed to initialize Langchain service:', error);
      this.status.langchain = false;
    }
  }

  public getStatus(): ServiceStatus {
    return { ...this.status };
  }

  public async processMessage(message: string, language?: string): Promise<any> {
    try {
      // Try WebSocket first
      if (this.status.websocket) {
        return new Promise((resolve, reject) => {
          this.wsService.sendMessage({
            type: 'chat',
            message,
            language,
          });
          // TODO: Handle response
          resolve({ success: true });
        });
      }

      // Fallback to conversation service
      if (this.status.conversation) {
        return await this.conversationService.sendMessage({
          message,
          sessionId: 'default',
          userId: 'default',
          language: language || 'en',
        });
      }

      // Fallback to AI service
      if (this.status.ai) {
        return await this.aiService.sendMessage(message, language);
      }

      // Final fallback
      return {
        success: false,
        error: 'No available service to process message',
      };
    } catch (error) {
      console.error('Failed to process message:', error);
      return {
        success: false,
        error: 'Failed to process message',
      };
    }
  }

  public async analyzeSymptoms(symptoms: SymptomAnalysisRequest): Promise<any> {
    try {
      // Try WebSocket first
      if (this.status.websocket) {
        return new Promise((resolve, reject) => {
          this.wsService.sendMessage({
            type: 'analyze_symptoms',
            symptoms,
          });
          // TODO: Handle response
          resolve({ success: true });
        });
      }

      // Fallback to AI service
      if (this.status.ai) {
        return await this.aiService.analyzeSymptoms(symptoms);
      }

      // Final fallback
      return {
        success: false,
        error: 'No available service to analyze symptoms',
      };
    } catch (error) {
      console.error('Failed to analyze symptoms:', error);
      return {
        success: false,
        error: 'Failed to analyze symptoms',
      };
    }
  }

  public async uploadMedicalImage(imageData: File): Promise<any> {
    try {
      // Try WebSocket first
      if (this.status.websocket) {
        return new Promise((resolve, reject) => {
          this.wsService.sendMessage({
            type: 'upload_image',
            data: imageData,
          });
          // TODO: Handle response
          resolve({ success: true });
        });
      }

      // Fallback to AI service
      if (this.status.ai) {
        return await this.aiService.uploadFile(imageData, 'image');
      }

      throw new Error('Medical image analysis not available');
    } catch (error) {
      console.error('Failed to analyze medical image:', error);
      return {
        success: false,
        error: 'Failed to analyze medical image',
      };
    }
  }

  public isReady(): boolean {
    return this.isInitialized && Object.values(this.status).some(status => status);
  }

  public async sendMessage(message: string, language?: string): Promise<any> {
    return this.processMessage(message, language);
  }

  public async detectLanguage(text: string): Promise<string> {
    try {
      // Simple language detection based on common patterns
      const patterns = {
        'en': /^[a-zA-Z\s.,!?]+$/,
        'es': /[áéíóúñ]/,
        'fr': /[àâäéèêëïîôöùûüÿç]/,
        'de': /[äöüß]/,
        'it': /[àèéìíîòóù]/,
        'pt': /[ãõç]/,
      };

      for (const [lang, pattern] of Object.entries(patterns)) {
        if (pattern.test(text)) {
          return lang;
        }
      }

      return 'en'; // Default to English
    } catch (error) {
      console.error('Failed to detect language:', error);
      return 'en';
    }
  }

  public async uploadFile(file: File, fileType: string): Promise<any> {
    try {
      if (this.status.ai) {
        return await this.aiService.uploadFile(file, fileType);
      }

      return {
        success: false,
        error: 'File upload not available',
      };
    } catch (error) {
      console.error('Failed to upload file:', error);
      return {
        success: false,
        error: 'Failed to upload file',
      };
    }
  }
}

// Export the singleton instance
export const unifiedServiceManager = UnifiedServiceManager.getInstance();
export default unifiedServiceManager; 