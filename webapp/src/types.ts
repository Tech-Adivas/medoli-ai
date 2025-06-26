export interface ChatMessage {
  id: string;
  text: string;
  isUser: boolean;
  timestamp: Date;
  language: string;
  confidence?: number;
  intent?: string;
  medicalContext?: any;
  medicalAnalysis?: any;
}

export interface User {
  id: string;
  username: string;
  email: string;
  fullName: string;
  name?: string;
  avatar?: string;
  role: string;
  preferredLanguage: string;
  createdAt: Date;
}

export interface MedicalAnalysis {
  id: string;
  imageType: string;
  analysisResult: any;
  aiExplanation: string;
  confidenceScore: number;
  severityLevel: string;
  createdAt: Date;
}

export interface SymptomAnalysis {
  id: string;
  symptoms: string[];
  analysis: string;
  recommendations: string[];
  severity: 'low' | 'medium' | 'high' | 'critical';
  createdAt: Date;
}

export interface AIResponse {
  response: string;
  confidence: number;
  intent: string;
  medicalContext?: any;
}

export interface VoiceResponse {
  audioUrl: string;
  duration: number;
  language: string;
}

export interface FileUploadResponse {
  success: boolean;
  fileId: string;
  fileName: string;
  fileSize: number;
  analysis?: MedicalAnalysis;
} 