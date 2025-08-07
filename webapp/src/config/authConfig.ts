import { platformDetection } from '../utils/platformDetection';

export interface AuthConfig {
  allowBiometric: boolean;
  allowFaceID: boolean;
  allowVoiceAuth: boolean;
  allowSocialAuth: boolean;
  allowEmailAuth: boolean;
  allowPhoneAuth: boolean;
  maxLoginAttempts: number;
  sessionTimeout: number;
  requireMFA: boolean;
}

export class AuthConfiguration {
  private static instance: AuthConfiguration;
  private platformInfo = platformDetection.getPlatformInfo();

  private constructor() {}

  public static getInstance(): AuthConfiguration {
    if (!AuthConfiguration.instance) {
      AuthConfiguration.instance = new AuthConfiguration();
    }
    return AuthConfiguration.instance;
  }

  public getConfig(): AuthConfig {
    const baseConfig: AuthConfig = {
      allowBiometric: false,
      allowFaceID: false,
      allowVoiceAuth: false,
      allowSocialAuth: true,
      allowEmailAuth: true,
      allowPhoneAuth: true,
      maxLoginAttempts: 5,
      sessionTimeout: 24 * 60 * 60 * 1000, // 24 hours
      requireMFA: false
    };

    // Enable biometric features only on mobile platforms
    if (this.platformInfo.supportsBiometric) {
      baseConfig.allowBiometric = true;
      baseConfig.allowVoiceAuth = true;
    }

    if (this.platformInfo.supportsFaceID) {
      baseConfig.allowFaceID = true;
    }

    // Platform-specific configurations
    switch (this.platformInfo.platform) {
      case 'ios':
        baseConfig.requireMFA = false; // iOS has built-in security
        break;
      case 'android':
        baseConfig.requireMFA = false; // Android has built-in security
        break;
      case 'web':
        baseConfig.requireMFA = true; // Web requires additional security
        baseConfig.maxLoginAttempts = 3; // Stricter limits for web
        break;
      case 'desktop':
        baseConfig.requireMFA = true;
        baseConfig.maxLoginAttempts = 3;
        break;
    }

    return baseConfig;
  }

  public isBiometricEnabled(): boolean {
    return this.getConfig().allowBiometric;
  }

  public isFaceIDEnabled(): boolean {
    return this.getConfig().allowFaceID;
  }

  public getAvailableAuthMethods(): string[] {
    const config = this.getConfig();
    const methods: string[] = [];

    if (config.allowEmailAuth) methods.push('email');
    if (config.allowPhoneAuth) methods.push('phone');
    if (config.allowSocialAuth) methods.push('social');
    if (config.allowBiometric) methods.push('biometric');
    if (config.allowFaceID) methods.push('faceid');
    if (config.allowVoiceAuth) methods.push('voice');

    return methods;
  }
}

export const authConfig = AuthConfiguration.getInstance(); 