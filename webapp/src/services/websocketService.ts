import { AIResponse, ChatMessage, User } from '../types';

export interface WebSocketMessage {
  type:
    | 'chat'
    | 'stream_chat'
    | 'chunk'
    | 'complete'
    | 'medical_analysis'
    | 'symptom_analysis'
    | 'voice_input'
    | 'error'
    | 'status'
    | 'ping'
    | 'pong';
  data: any;
  timestamp: number;
  messageId?: string;
}

export interface ChatRequest {
  message: string;
  language: string;
  context?: any;
  userId?: string;
}

export interface MedicalAnalysisRequest {
  imageData: string;
  imageType: string;
  language: string;
  userId?: string;
}

export interface SymptomAnalysisRequest {
  symptoms: string[];
  language: string;
  userId?: string;
}

export class WebSocketService {
  private ws: WebSocket | null = null;
  private reconnectAttempts = 0;
  private maxReconnectAttempts = 5;
  private reconnectDelay = 1000;
  private isConnecting = false;
  private heartbeatInterval: NodeJS.Timeout | null = null;
  private onConnectCallback: (() => void) | null = null;
  private onDisconnectCallback: (() => void) | null = null;
  private onMessageCallback: ((message: any) => void) | null = null;
  private messageCallbacks = new Map<string, (response: any) => void>();

  constructor(private baseUrl: string = 'ws://localhost:8000/ws') {
    this.connect = this.connect.bind(this);
    this.disconnect = this.disconnect.bind(this);
    this.sendMessage = this.sendMessage.bind(this);
  }

  async connect(): Promise<void> {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      console.log('WebSocket already connected');
      return;
    }

    if (this.isConnecting) {
      console.log('WebSocket connection already in progress');
      return;
    }

    this.isConnecting = true;

    return new Promise((resolve, reject) => {
      try {
        const wsUrl = (window as any).__REACT_APP_WS_URL__ || this.baseUrl;
        this.ws = new WebSocket(wsUrl);

        this.ws.onopen = () => {
          console.log('WebSocket connected');
          this.isConnecting = false;
          this.reconnectAttempts = 0;
          this.startHeartbeat();
          this.emit('connected', {});
          if (this.onConnectCallback) {
            try {
              this.onConnectCallback();
            } catch (error) {
              console.error('Error in onConnect callback:', error);
            }
          }
          resolve();
        };

        this.ws.onclose = (event) => {
          console.log('WebSocket disconnected:', event.code, event.reason);
          this.isConnecting = false;
          this.stopHeartbeat();
          this.emit('disconnected', { code: event.code, reason: event.reason });
          
          if (this.onDisconnectCallback) {
            try {
              this.onDisconnectCallback();
            } catch (error) {
              console.error('Error in onDisconnect callback:', error);
            }
          }
          
          if (event.code !== 1000 && this.reconnectAttempts < this.maxReconnectAttempts) {
            this.reconnectAttempts++;
            console.log(`Attempting to reconnect (${this.reconnectAttempts}/${this.maxReconnectAttempts})...`);
            const delay = this.reconnectDelay * Math.pow(2, this.reconnectAttempts - 1);
            setTimeout(() => {
              if (this.ws?.readyState !== WebSocket.OPEN) {
                this.connect().catch(console.error);
              }
            }, delay);
          }
        };

        this.ws.onerror = (error) => {
          console.error('WebSocket error:', error);
          this.isConnecting = false;
          reject(error);
        };

        this.ws.onmessage = (event) => {
          try {
            const message = JSON.parse(event.data);
            this.handleMessage(message);
          } catch (error) {
            console.error('Error parsing WebSocket message:', error);
          }
        };
      } catch (error) {
        console.error('Error creating WebSocket connection:', error);
        this.isConnecting = false;
        reject(error);
      }
    });
  }

  private handleMessage(message: any) {
    try {
      // Handle heartbeat
      if (message.type === 'pong') {
        return;
      }

      // Handle message callbacks
      if (message.messageId && this.messageCallbacks.has(message.messageId)) {
        const callback = this.messageCallbacks.get(message.messageId);
        if (callback) {
          callback(message);
          this.messageCallbacks.delete(message.messageId);
        }
      }

      if (this.onMessageCallback) {
        this.onMessageCallback(message);
      }
    } catch (error) {
      console.error('Error handling WebSocket message:', error);
    }
  }

  private startHeartbeat(): void {
    if (this.heartbeatInterval) {
      clearInterval(this.heartbeatInterval);
    }
    
    this.heartbeatInterval = setInterval(() => {
      try {
        if (this.ws && this.ws.readyState === WebSocket.OPEN) {
          this.ws.send(JSON.stringify({ type: 'ping' }));
        }
      } catch (error) {
        console.error('Error sending heartbeat:', error);
      }
    }, 30000);
  }

  private stopHeartbeat(): void {
    if (this.heartbeatInterval) {
      clearInterval(this.heartbeatInterval);
      this.heartbeatInterval = null;
    }
  }

  disconnect(): void {
    this.stopHeartbeat();
    if (this.ws) {
      try {
        this.ws.close(1000, 'Manual disconnect');
      } catch (error) {
        console.error('Error closing WebSocket:', error);
      }
      this.ws = null;
    }
    this.messageCallbacks.clear();
    this.isConnecting = false;
  }

  sendMessage(message: any): void {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      try {
        this.ws.send(JSON.stringify(message));
      } catch (error) {
        console.error('Error sending WebSocket message:', error);
      }
    } else {
      console.warn('WebSocket not connected, message not sent');
    }
  }

  onConnect(callback: () => void) {
    this.onConnectCallback = callback;
  }

  onDisconnect(callback: () => void) {
    this.onDisconnectCallback = callback;
  }

  onMessage(callback: (message: any) => void) {
    this.onMessageCallback = callback;
  }

  isConnected(): boolean {
    return this.ws !== null && this.ws.readyState === WebSocket.OPEN;
  }

  private emit(event: string, data: any) {
    try {
      window.dispatchEvent(new CustomEvent(`websocket-${event}`, { detail: data }));
    } catch (error) {
      console.error('Error emitting WebSocket event:', error);
    }
  }

  // Real-time chat methods
  async sendChatMessage(request: ChatRequest): Promise<AIResponse> {
    const messageId = this.generateMessageId();
    
    return new Promise((resolve, reject) => {
      this.messageCallbacks.set(messageId, (response) => {
        resolve(response);
      });

      this.sendMessage({
        type: 'chat',
        data: request,
        timestamp: Date.now(),
        messageId
      });

      // Timeout after 30 seconds
      setTimeout(() => {
        if (this.messageCallbacks.has(messageId)) {
          this.messageCallbacks.delete(messageId);
          reject(new Error('Request timeout'));
        }
      }, 30000);
    });
  }

  async analyzeMedicalImage(request: MedicalAnalysisRequest): Promise<any> {
    const messageId = this.generateMessageId();
    
    return new Promise((resolve, reject) => {
      this.messageCallbacks.set(messageId, (response) => {
        resolve(response);
      });

      this.sendMessage({
        type: 'medical_analysis',
        data: request,
        timestamp: Date.now(),
        messageId
      });

      setTimeout(() => {
        if (this.messageCallbacks.has(messageId)) {
          this.messageCallbacks.delete(messageId);
          reject(new Error('Request timeout'));
        }
      }, 60000); // Longer timeout for image analysis
    });
  }

  async analyzeSymptoms(request: SymptomAnalysisRequest): Promise<any> {
    const messageId = this.generateMessageId();
    
    return new Promise((resolve, reject) => {
      this.messageCallbacks.set(messageId, (response) => {
        resolve(response);
      });

      this.sendMessage({
        type: 'symptom_analysis',
        data: request,
        timestamp: Date.now(),
        messageId
      });

      setTimeout(() => {
        if (this.messageCallbacks.has(messageId)) {
          this.messageCallbacks.delete(messageId);
          reject(new Error('Request timeout'));
        }
      }, 30000);
    });
  }

  // Utility methods
  private generateMessageId(): string {
    return `msg_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
  }

  // Stream chat for real-time responses
  streamChatMessage(request: ChatRequest, onChunk: (chunk: string) => void): Promise<void> {
    const messageId = this.generateMessageId();
    
    return new Promise((resolve, reject) => {
      let isComplete = false;

      this.messageCallbacks.set(messageId, (response) => {
        if (response.type === 'chunk') {
          onChunk(response.content);
        } else if (response.type === 'complete') {
          isComplete = true;
          resolve();
        }
      });

      this.sendMessage({
        type: 'stream_chat',
        data: request,
        timestamp: Date.now(),
        messageId
      });

      setTimeout(() => {
        if (!isComplete && this.messageCallbacks.has(messageId)) {
          this.messageCallbacks.delete(messageId);
          reject(new Error('Stream timeout'));
        }
      }, 60000);
    });
  }
} 