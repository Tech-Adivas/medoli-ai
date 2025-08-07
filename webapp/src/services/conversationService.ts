import { WebSocketService } from './websocketService';
import { VoiceService } from './voiceService';

export interface ConversationMessage {
  id: string;
  text: string;
  sender: 'user' | 'ai' | 'system' | 'human';
  timestamp: Date;
  type: 'text' | 'voice' | 'image' | 'file' | 'system' | 'analysis' | 'human_response';
  metadata?: {
    fileName?: string;
    fileSize?: string;
    imageUrl?: string;
    voiceUrl?: string;
    duration?: number;
    analysisType?: string;
    confidence?: number;
    suggestions?: string[];
    urgency?: 'low' | 'medium' | 'high' | 'urgent';
    category?: string;
    tags?: string[];
    humanAgent?: {
      id: string;
      name: string;
      specialty: string;
      avatar: string;
      rating: number;
    };
    sentiment?: 'positive' | 'negative' | 'neutral';
    language?: string;
  };
  isStreaming?: boolean;
  isTyping?: boolean;
  reactions?: {
    like?: boolean;
    helpful?: boolean;
    urgent?: boolean;
  };
  context?: {
    previousMessages?: string[];
    userProfile?: any;
    sessionData?: any;
    conversationHistory?: any;
  };
}

export interface ConversationSession {
  id: string;
  title: string;
  startTime: Date;
  lastActivity: Date;
  messageCount: number;
  category: string;
  status: 'active' | 'paused' | 'completed' | 'archived' | 'escalated';
  participants: string[];
  tags: string[];
  summary?: string;
  humanAgent?: {
    id: string;
    name: string;
    specialty: string;
    avatar: string;
    rating: number;
    availability: 'online' | 'offline' | 'busy';
  };
  priority: 'low' | 'medium' | 'high' | 'urgent';
  estimatedWaitTime?: number;
}

export interface HumanAgent {
  id: string;
  name: string;
  specialty: string;
  avatar: string;
  rating: number;
  experience: string;
  languages: string[];
  availability: 'online' | 'offline' | 'busy';
  currentSessions: number;
  maxSessions: number;
  specialties: string[];
  certifications: string[];
  responseTime: number; // average response time in seconds
}

export interface ConversationRequest {
  message: string;
  sessionId: string;
  userId: string;
  language: string;
  context?: any;
  priority?: 'low' | 'medium' | 'high' | 'urgent';
  category?: string;
  analysisType?: string;
}

export interface EscalationRequest {
  sessionId: string;
  reason: string;
  priority: 'medium' | 'high' | 'urgent';
  category: string;
  userId: string;
  currentContext: any;
}

export interface AnalysisResult {
  id: string;
  sessionId: string;
  type: string;
  summary: string;
  confidence: number;
  recommendations: string[];
  urgency: 'low' | 'medium' | 'high' | 'urgent';
  category: string;
  tags: string[];
  timestamp: Date;
  metadata: any;
}

export class ConversationService {
  private wsService: WebSocketService;
  private voiceService: VoiceService;
  private messageCallbacks: Map<string, (message: ConversationMessage) => void> = new Map();
  private sessionCallbacks: Map<string, (session: ConversationSession) => void> = new Map();
  private analysisCallbacks: Map<string, (result: AnalysisResult) => void> = new Map();
  private humanAgentCallbacks: Map<string, (agent: HumanAgent) => void> = new Map();
  private isInitialized = false;

  constructor(wsUrl?: string) {
    this.wsService = new WebSocketService({
      url: wsUrl || 'ws://localhost:8000/api/v1/ps4-ps5-ps6/ps4/ws',
      reconnectAttempts: 5,
      reconnectDelay: 1000,
    });
    this.voiceService = new VoiceService();
    this.setupWebSocketHandlers();
  }

  private setupWebSocketHandlers() {
    this.wsService.onMessage('default', (message: any) => {
      this.handleWebSocketMessage(message);
    });

    this.wsService.onConnect(() => {
      console.log('ConversationService: WebSocket connected');
      this.isInitialized = true;
    });

    this.wsService.onDisconnect(() => {
      console.log('ConversationService: WebSocket disconnected');
      this.isInitialized = false;
    });
  }

  private handleWebSocketMessage(message: any) {
    switch (message.type) {
      case 'conversation_message':
        this.handleConversationMessage(message.data);
        break;
      case 'session_update':
        this.handleSessionUpdate(message.data);
        break;
      case 'analysis_result':
        this.handleAnalysisResult(message.data);
        break;
      case 'human_agent_assigned':
        this.handleHumanAgentAssignment(message.data);
        break;
      case 'escalation_request':
        this.handleEscalationRequest(message.data);
        break;
      case 'typing_indicator':
        this.handleTypingIndicator(message.data);
        break;
      case 'voice_message':
        this.handleVoiceMessage(message.data);
        break;
      case 'file_upload_progress':
        this.handleFileUploadProgress(message.data);
        break;
      default:
        console.log('ConversationService: Unknown message type:', message.type);
    }
  }

  private handleConversationMessage(data: any) {
    const message: ConversationMessage = {
      id: data.messageId,
      text: data.text,
      sender: data.sender,
      timestamp: new Date(data.timestamp),
      type: data.type,
      metadata: data.metadata,
      isStreaming: data.isStreaming,
      isTyping: data.isTyping,
      reactions: data.reactions,
      context: data.context,
    };

    // Notify all registered callbacks
    this.messageCallbacks.forEach((callback) => {
      try {
        callback(message);
      } catch (error) {
        console.error('Error in message callback:', error);
      }
    });
  }

  private handleSessionUpdate(data: any) {
    const session: ConversationSession = {
      id: data.sessionId,
      title: data.title,
      startTime: new Date(data.startTime),
      lastActivity: new Date(data.lastActivity),
      messageCount: data.messageCount,
      category: data.category,
      status: data.status,
      participants: data.participants,
      tags: data.tags,
      summary: data.summary,
      humanAgent: data.humanAgent,
      priority: data.priority,
      estimatedWaitTime: data.estimatedWaitTime,
    };

    this.sessionCallbacks.forEach((callback) => {
      try {
        callback(session);
      } catch (error) {
        console.error('Error in session callback:', error);
      }
    });
  }

  private handleAnalysisResult(data: any) {
    const result: AnalysisResult = {
      id: data.id,
      sessionId: data.sessionId,
      type: data.type,
      summary: data.summary,
      confidence: data.confidence,
      recommendations: data.recommendations,
      urgency: data.urgency,
      category: data.category,
      tags: data.tags,
      timestamp: new Date(data.timestamp),
      metadata: data.metadata,
    };

    this.analysisCallbacks.forEach((callback) => {
      try {
        callback(result);
      } catch (error) {
        console.error('Error in analysis callback:', error);
      }
    });
  }

  private handleHumanAgentAssignment(data: any) {
    const agent: HumanAgent = {
      id: data.id,
      name: data.name,
      specialty: data.specialty,
      avatar: data.avatar,
      rating: data.rating,
      experience: data.experience,
      languages: data.languages,
      availability: data.availability,
      currentSessions: data.currentSessions,
      maxSessions: data.maxSessions,
      specialties: data.specialties,
      certifications: data.certifications,
      responseTime: data.responseTime,
    };

    this.humanAgentCallbacks.forEach((callback) => {
      try {
        callback(agent);
      } catch (error) {
        console.error('Error in human agent callback:', error);
      }
    });
  }

  private handleEscalationRequest(data: any) {
    console.log('Escalation request received:', data);
    // Handle escalation logic
  }

  private handleTypingIndicator(data: any) {
    const message: ConversationMessage = {
      id: `typing_${Date.now()}`,
      text: '',
      sender: data.sender,
      timestamp: new Date(),
      type: 'text',
      isTyping: data.isTyping,
    };

    this.messageCallbacks.forEach((callback) => {
      try {
        callback(message);
      } catch (error) {
        console.error('Error in typing indicator callback:', error);
      }
    });
  }

  private handleVoiceMessage(data: any) {
    const message: ConversationMessage = {
      id: data.messageId,
      text: data.text,
      sender: data.sender,
      timestamp: new Date(data.timestamp),
      type: 'voice',
      metadata: {
        voiceUrl: data.voiceUrl,
        duration: data.duration,
        language: data.language,
      },
    };

    this.messageCallbacks.forEach((callback) => {
      try {
        callback(message);
      } catch (error) {
        console.error('Error in voice message callback:', error);
      }
    });
  }

  private handleFileUploadProgress(data: any) {
    console.log('File upload progress:', data);
    // Handle file upload progress
  }

  // Public methods

  async connect(): Promise<void> {
    await this.wsService.connect();
  }

  disconnect(): void {
    this.wsService.disconnect();
  }

  isConnected(): boolean {
    return this.wsService.isConnected();
  }

  async sendMessage(request: ConversationRequest): Promise<void> {
    if (!this.isConnected()) {
      throw new Error('WebSocket not connected');
    }

    const message = {
      type: 'conversation_message',
      data: request,
      timestamp: Date.now(),
    };

    this.wsService.sendMessage(message);
  }

  async sendVoiceMessage(sessionId: string, audioBlob: Blob, language: string): Promise<void> {
    if (!this.isConnected()) {
      throw new Error('WebSocket not connected');
    }

    // Convert audio blob to base64
    const arrayBuffer = await audioBlob.arrayBuffer();
    const base64Audio = btoa(String.fromCharCode(...Array.from(new Uint8Array(arrayBuffer))));

    const message = {
      type: 'voice_message',
      data: {
        sessionId,
        audioData: base64Audio,
        language,
        timestamp: Date.now(),
      },
      timestamp: Date.now(),
    };

    this.wsService.sendMessage(message);
  }

  async uploadFile(sessionId: string, file: File): Promise<void> {
    if (!this.isConnected()) {
      throw new Error('WebSocket not connected');
    }

    // Convert file to base64
    const arrayBuffer = await file.arrayBuffer();
    const base64File = btoa(String.fromCharCode(...Array.from(new Uint8Array(arrayBuffer))));

    const message = {
      type: 'file_upload',
      data: {
        sessionId,
        fileName: file.name,
        fileSize: file.size,
        fileType: file.type,
        fileData: base64File,
        timestamp: Date.now(),
      },
      timestamp: Date.now(),
    };

    this.wsService.sendMessage(message);
  }

  async requestEscalation(request: EscalationRequest): Promise<void> {
    if (!this.isConnected()) {
      throw new Error('WebSocket not connected');
    }

    const message = {
      type: 'escalation_request',
      data: request,
      timestamp: Date.now(),
    };

    this.wsService.sendMessage(message);
  }

  async requestAnalysis(sessionId: string, analysisType: string, context: any): Promise<void> {
    if (!this.isConnected()) {
      throw new Error('WebSocket not connected');
    }

    const message = {
      type: 'analysis_request',
      data: {
        sessionId,
        analysisType,
        context,
        timestamp: Date.now(),
      },
      timestamp: Date.now(),
    };

    this.wsService.sendMessage(message);
  }

  async getAvailableHumanAgents(category: string, language: string): Promise<HumanAgent[]> {
    if (!this.isConnected()) {
      throw new Error('WebSocket not connected');
    }

    const message = {
      type: 'get_available_agents',
      data: {
        category,
        language,
        timestamp: Date.now(),
      },
      timestamp: Date.now(),
    };

    this.wsService.sendMessage(message);

    // Return mock data for now
    return [
      {
        id: 'agent_1',
        name: 'Dr. Sarah Chen',
        specialty: 'Cardiovascular Surgery',
        avatar: '👩‍⚕️',
        rating: 4.9,
        experience: '15 years',
        languages: ['English', 'Mandarin', 'Spanish'],
        availability: 'online',
        currentSessions: 2,
        maxSessions: 5,
        specialties: ['Heart Surgery', 'Cardiac Imaging', 'Minimally Invasive Procedures'],
        certifications: ['Board Certified Cardiothoracic Surgeon', 'Fellowship in Advanced Cardiac Surgery'],
        responseTime: 30,
      },
      {
        id: 'agent_2',
        name: 'Dr. Marcus Rodriguez',
        specialty: 'Neurology',
        avatar: '👨‍⚕️',
        rating: 4.8,
        experience: '12 years',
        languages: ['English', 'Spanish', 'Portuguese'],
        availability: 'online',
        currentSessions: 1,
        maxSessions: 4,
        specialties: ['Brain Surgery', 'Neurological Disorders', 'AI-Assisted Diagnostics'],
        certifications: ['Board Certified Neurologist', 'Fellowship in Neurosurgery'],
        responseTime: 45,
      },
    ];
  }

  async getConversationHistory(userId: string, limit: number = 50): Promise<ConversationSession[]> {
    if (!this.isConnected()) {
      throw new Error('WebSocket not connected');
    }

    const message = {
      type: 'get_conversation_history',
      data: {
        userId,
        limit,
        timestamp: Date.now(),
      },
      timestamp: Date.now(),
    };

    this.wsService.sendMessage(message);

    // Return mock data for now
    return [
      {
        id: 'session_1',
        title: 'Previous Analysis Session',
        startTime: new Date(Date.now() - 86400000),
        lastActivity: new Date(Date.now() - 3600000),
        messageCount: 15,
        category: 'analysis',
        status: 'completed',
        participants: [userId, 'medoli-ai'],
        tags: ['analysis', 'completed'],
        summary: 'Discussed health symptoms and received AI analysis',
        priority: 'medium',
      },
      {
        id: 'session_2',
        title: 'Human Consultation Session',
        startTime: new Date(Date.now() - 172800000),
        lastActivity: new Date(Date.now() - 7200000),
        messageCount: 25,
        category: 'consultation',
        status: 'completed',
        participants: [userId, 'medoli-ai', 'human_agent_1'],
        tags: ['consultation', 'human_agent', 'completed'],
        summary: 'Escalated to human specialist for detailed consultation',
        priority: 'high',
        humanAgent: {
          id: 'agent_1',
          name: 'Dr. Sarah Chen',
          specialty: 'Cardiovascular Surgery',
          avatar: '👩‍⚕️',
          rating: 4.9,
          availability: 'online',
        },
      },
    ];
  }

  // Event listeners

  onMessage(callback: (message: ConversationMessage) => void): () => void {
    const id = Math.random().toString(36).substr(2, 9);
    this.messageCallbacks.set(id, callback);

    return () => {
      this.messageCallbacks.delete(id);
    };
  }

  onSessionUpdate(callback: (session: ConversationSession) => void): () => void {
    const id = Math.random().toString(36).substr(2, 9);
    this.sessionCallbacks.set(id, callback);

    return () => {
      this.sessionCallbacks.delete(id);
    };
  }

  onAnalysisResult(callback: (result: AnalysisResult) => void): () => void {
    const id = Math.random().toString(36).substr(2, 9);
    this.analysisCallbacks.set(id, callback);

    return () => {
      this.analysisCallbacks.delete(id);
    };
  }

  onHumanAgentAssignment(callback: (agent: HumanAgent) => void): () => void {
    const id = Math.random().toString(36).substr(2, 9);
    this.humanAgentCallbacks.set(id, callback);

    return () => {
      this.humanAgentCallbacks.delete(id);
    };
  }

  // Voice service integration

  async startVoiceRecording(): Promise<string> {
    return this.voiceService.startListening();
  }

  async stopVoiceRecording(): Promise<{ success: boolean; text: string; audioBlob?: Blob }> {
    this.voiceService.stopListening();
    // Since stopListening doesn't return the result, we need to handle this differently
    // For now, return a mock result - in a real implementation, you'd need to capture the result
    return {
      success: true,
      text: '',
      audioBlob: undefined
    };
  }

  async playVoiceMessage(audioUrl: string): Promise<void> {
    // Implement voice message playback
    const audio = new Audio(audioUrl);
    await audio.play();
  }

  // Utility methods

  generateSessionId(): string {
    return `session_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
  }

  formatMessageTime(timestamp: Date): string {
    return timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  }

  getMessagePriority(message: ConversationMessage): 'low' | 'medium' | 'high' | 'urgent' {
    if (message.metadata?.urgency) {
      return message.metadata.urgency;
    }
    
    // Analyze message content for urgency indicators
    const urgentKeywords = ['emergency', 'urgent', 'critical', 'immediate', 'severe'];
    const highKeywords = ['important', 'serious', 'concerning', 'worried'];
    
    const text = message.text.toLowerCase();
    
    if (urgentKeywords.some(keyword => text.includes(keyword))) {
      return 'urgent';
    }
    
    if (highKeywords.some(keyword => text.includes(keyword))) {
      return 'high';
    }
    
    return 'medium';
  }

  // Cleanup
  destroy(): void {
    this.wsService.destroy();
    this.messageCallbacks.clear();
    this.sessionCallbacks.clear();
    this.analysisCallbacks.clear();
    this.humanAgentCallbacks.clear();
  }
} 