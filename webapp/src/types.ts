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

// Medical Report Types
export type ReportType = 'blood' | 'urine' | 'sugar' | 'xray' | 'ecg' | 'general' | 'document';

export interface MedicalReport {
  id: string;
  reportType: ReportType;
  fileName: string;
  uploadDate: Date;
  analysis: {
    extractedData: Record<string, any>;
    normalRanges: Record<string, any>;
    abnormalValues: string[];
    summary: string;
    recommendations: string[];
    severity: 'normal' | 'mild' | 'moderate' | 'severe' | 'critical';
    confidence: number;
  };
  ocrText?: string;
  aiInterpretation: string;
  nextSteps: string[];
  requiresDoctorConsultation: boolean;
  urgencyLevel: 'routine' | 'soon' | 'urgent' | 'emergency';
}

// Doctor Contact Types
export interface Doctor {
  id: string;
  name: string;
  specialization: string;
  experience: number;
  rating: number;
  availability: 'online' | 'offline' | 'both';
  consultationFee: number;
  languages: string[];
  image?: string;
}

export interface ConsultationRequest {
  id: string;
  patientId: string;
  doctorId: string;
  symptoms: string[];
  urgency: 'routine' | 'soon' | 'urgent' | 'emergency';
  preferredLanguage: string;
  scheduledTime?: Date;
  status: 'pending' | 'confirmed' | 'completed' | 'cancelled';
  createdAt: Date;
}

// Subscription Types
export interface SubscriptionPlan {
  id: string;
  name: string;
  price: number;
  currency: string;
  interval: 'monthly' | 'yearly';
  features: string[];
  maxReportsPerMonth: number;
  maxConsultationsPerMonth: number;
  prioritySupport: boolean;
  aiFeatures: string[];
}

export interface UserSubscription {
  id: string;
  userId: string;
  planId: string;
  status: 'active' | 'expired' | 'cancelled';
  startDate: Date;
  endDate: Date;
  autoRenew: boolean;
  usage: {
    reportsUsed: number;
    consultationsUsed: number;
    reportsLimit: number;
    consultationsLimit: number;
  };
}

// Nutrition Types
export interface NutritionFeedback {
  id: string;
  userId: string;
  analysis: {
    currentDiet: string[];
    nutritionalGaps: string[];
    recommendations: string[];
    mealPlan: {
      breakfast: string[];
      lunch: string[];
      dinner: string[];
      snacks: string[];
    };
    supplements: string[];
    restrictions: string[];
  };
  healthGoals: string[];
  medicalConditions: string[];
  createdAt: Date;
  updatedAt: Date;
} 