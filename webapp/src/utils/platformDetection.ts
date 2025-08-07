/**
 * Platform detection utility for Medoli AI
 * Determines the current platform and available authentication methods
 */

export interface PlatformInfo {
  isMobile: boolean;
  isIOS: boolean;
  isAndroid: boolean;
  isWeb: boolean;
  isDesktop: boolean;
  supportsBiometric: boolean;
  supportsFaceID: boolean;
  platform: 'ios' | 'android' | 'web' | 'desktop' | 'unknown';
}

export class PlatformDetection {
  private static instance: PlatformDetection;
  private platformInfo: PlatformInfo;

  private constructor() {
    this.platformInfo = this.detectPlatform();
  }

  public static getInstance(): PlatformDetection {
    if (!PlatformDetection.instance) {
      PlatformDetection.instance = new PlatformDetection();
    }
    return PlatformDetection.instance;
  }

  public getPlatformInfo(): PlatformInfo {
    return { ...this.platformInfo };
  }

  public isMobile(): boolean {
    return this.platformInfo.isMobile;
  }

  public isIOS(): boolean {
    return this.platformInfo.isIOS;
  }

  public isAndroid(): boolean {
    return this.platformInfo.isAndroid;
  }

  public isWeb(): boolean {
    return this.platformInfo.isWeb;
  }

  public supportsBiometric(): boolean {
    return this.platformInfo.supportsBiometric;
  }

  public supportsFaceID(): boolean {
    return this.platformInfo.supportsFaceID;
  }

  private detectPlatform(): PlatformInfo {
    // Safety check for SSR or when navigator is not available
    if (typeof window === 'undefined' || typeof navigator === 'undefined') {
      return {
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

    const userAgent = navigator.userAgent.toLowerCase();
    const isIOS = /iphone|ipad|ipod/.test(userAgent);
    const isAndroid = /android/.test(userAgent);
    const isMobile = isIOS || isAndroid || /mobile|tablet/.test(userAgent);
    const isWeb = !isMobile && typeof window !== 'undefined';
    const isDesktop = !isMobile && isWeb;

    // Biometric support is only available on mobile platforms
    const supportsBiometric = isMobile;
    const supportsFaceID = isIOS; // Face ID is iOS-specific

    let platform: 'ios' | 'android' | 'web' | 'desktop' | 'unknown';
    if (isIOS) platform = 'ios';
    else if (isAndroid) platform = 'android';
    else if (isWeb) platform = 'web';
    else if (isDesktop) platform = 'desktop';
    else platform = 'unknown';

    return {
      isMobile,
      isIOS,
      isAndroid,
      isWeb,
      isDesktop,
      supportsBiometric,
      supportsFaceID,
      platform
    };
  }
}

// Export singleton instance
export const platformDetection = PlatformDetection.getInstance(); 