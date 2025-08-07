import { platformDetection } from '../utils/platformDetection';

export interface User {
  id: string;
  name: string;
  email: string;
  authMethod: string;
  avatar?: string;
  role: 'patient' | 'doctor' | 'admin';
  permissions: string[];
  lastLogin: Date;
  isVerified: boolean;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface RegisterFormData {
  email: string;
  password: string;
  username: string;
  full_name: string;
  role: string;
  preferred_language: string;
  phone_number: string;
  emergency_contact: string;
  gender: string;
}

export interface LoginResponse {
  success: boolean;
  user: User | null;
  message?: string;
}

export interface RegisterResponse {
  success: boolean;
  user: User | null;
  message?: string;
}

export class AuthService {
  private platformInfo: any;

  constructor() {
    try {
      this.platformInfo = platformDetection.getPlatformInfo();
    } catch (error) {
      console.warn('Failed to initialize platform detection:', error);
      // Fallback platform info
      this.platformInfo = {
        isMobile: false,
        isIOS: false,
        isAndroid: false,
        isWeb: true,
        isDesktop: true,
        supportsBiometric: false,
        supportsFaceID: false,
        platform: 'web'
      };
    }
  }

  async login(credentials: LoginRequest): Promise<LoginResponse> {
    try {
      // Mock implementation for now
      const user: User = {
        id: '1',
        name: 'Test User',
        email: credentials.email,
        authMethod: 'email',
        role: 'patient',
        permissions: [],
        lastLogin: new Date(),
        isVerified: true
      };
      return { success: true, user };
    } catch (error: any) {
      return { success: false, user: null, message: error.message };
    }
  }

  async register(credentials: RegisterFormData): Promise<RegisterResponse> {
    try {
      // Mock implementation for now
      const user: User = {
        id: '1',
        name: credentials.full_name,
        email: credentials.email,
        authMethod: 'email',
        role: credentials.role as 'patient' | 'doctor' | 'admin',
        permissions: [],
        lastLogin: new Date(),
        isVerified: true
      };
      return { success: true, user };
    } catch (error: any) {
      return { success: false, user: null, message: error.message };
    }
  }

  isBiometricAvailable(): boolean {
    return this.platformInfo.supportsBiometric;
  }

  isFaceIDAvailable(): boolean {
    return this.platformInfo.supportsFaceID;
  }
}

export const authService = new AuthService();
export default authService; 