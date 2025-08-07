import { SymptomAnalysisRequest } from '../types';

// WebSocket service types
export interface ChatRequest {
  message: string;
  context?: string;
}

export interface MedicalAnalysisRequest {
  text: string;
  analysisType: string;
}

export interface WebSocketConfig {
  url: string;
  reconnectAttempts?: number;
  reconnectDelay?: number;
}

export interface WebSocketCallback {
  (data: any): void;
}

export class WebSocketService {
  private ws: WebSocket | null = null;
  private messageQueue: any[] = [];
  private isConnectedFlag = false;
  private reconnectAttempts = 0;
  private maxReconnectAttempts = 5;
  private reconnectDelay = 1000; // Start with 1 second delay
  private url: string;
  private onConnectCallback?: () => void;
  private onDisconnectCallback?: () => void;
  private onMessageCallbacks: Map<string, WebSocketCallback[]> = new Map();

  constructor(config: WebSocketConfig) {
    this.url = config.url;
    if (config.reconnectAttempts) {
      this.maxReconnectAttempts = config.reconnectAttempts;
    }
    if (config.reconnectDelay) {
      this.reconnectDelay = config.reconnectDelay;
    }
  }

  public async connect(): Promise<void> {
    if (this.reconnectAttempts >= this.maxReconnectAttempts) {
      console.error('Max reconnection attempts reached');
      return;
    }

    try {
      this.ws = new WebSocket(this.url);

      this.ws.onopen = () => {
        console.log('WebSocket connected');
        this.isConnectedFlag = true;
        this.reconnectAttempts = 0;
        this.reconnectDelay = 1000;
        this.processMessageQueue();
        this.onConnectCallback?.();
      };

      this.ws.onclose = () => {
        console.log('WebSocket disconnected');
        this.isConnectedFlag = false;
        this.reconnectAttempts++;
        this.onDisconnectCallback?.();
        setTimeout(() => this.connect(), this.reconnectDelay);
        this.reconnectDelay *= 2; // Exponential backoff
      };

      this.ws.onerror = (error) => {
        console.error('WebSocket error:', error);
      };

      this.ws.onmessage = (event) => {
        const data = JSON.parse(event.data);
        console.log('Received message:', data);
        
        // Call all registered callbacks for this message type
        const messageType = data.type || 'default';
        const callbacks = this.onMessageCallbacks.get(messageType) || [];
        callbacks.forEach(callback => callback(data));
      };
    } catch (error) {
      console.error('Failed to create WebSocket connection:', error);
      this.reconnectAttempts++;
      setTimeout(() => this.connect(), this.reconnectDelay);
      this.reconnectDelay *= 2;
    }
  }

  private processMessageQueue() {
    while (this.messageQueue.length > 0 && this.isConnectedFlag) {
      const message = this.messageQueue.shift();
      this.sendMessage(message);
    }
  }

  public sendMessage(message: any) {
    if (this.isConnectedFlag && this.ws) {
      try {
        this.ws.send(JSON.stringify(message));
      } catch (error) {
        console.error('Failed to send message:', error);
        this.messageQueue.push(message);
      }
    } else {
      this.messageQueue.push(message);
    }
  }

  public disconnect() {
    if (this.ws) {
      this.ws.close();
    }
  }

  public destroy() {
    this.disconnect();
    this.onMessageCallbacks.clear();
    this.onConnectCallback = undefined;
    this.onDisconnectCallback = undefined;
    this.messageQueue = [];
  }

  public onConnect(callback: () => void) {
    this.onConnectCallback = callback;
  }

  public onDisconnect(callback: () => void) {
    this.onDisconnectCallback = callback;
  }

  public onMessage(messageType: string, callback: WebSocketCallback) {
    const callbacks = this.onMessageCallbacks.get(messageType) || [];
    callbacks.push(callback);
    this.onMessageCallbacks.set(messageType, callbacks);
  }

  public removeMessageCallback(messageType: string, callback: WebSocketCallback) {
    const callbacks = this.onMessageCallbacks.get(messageType) || [];
    const index = callbacks.indexOf(callback);
    if (index !== -1) {
      callbacks.splice(index, 1);
      this.onMessageCallbacks.set(messageType, callbacks);
    }
  }

  public isConnected(): boolean {
    return this.isConnectedFlag;
  }

  public getUrl(): string {
    return this.url;
  }

  public getMessageQueueLength(): number {
    return this.messageQueue.length;
  }

  public clearMessageQueue() {
    this.messageQueue = [];
  }
}