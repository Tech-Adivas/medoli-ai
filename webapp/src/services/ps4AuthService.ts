/**
 * PS4, PS5, PS6 Authentication Service
 * Handles authentication for PS services
 */

export class PS4AuthService {
  private static instance: PS4AuthService;
  private authToken: string | null = null;

  private constructor() {
    // Load token from localStorage on initialization
    this.authToken = localStorage.getItem('authToken');
  }

  public static getInstance(): PS4AuthService {
    if (!PS4AuthService.instance) {
      PS4AuthService.instance = new PS4AuthService();
    }
    return PS4AuthService.instance;
  }

  /**
   * Get authentication headers for API requests
   */
  public getAuthHeaders(isFileUpload: boolean = false): Record<string, string> {
    const headers: Record<string, string> = {};
    
    // Only set Content-Type for non-file uploads
    if (!isFileUpload) {
      headers['Content-Type'] = 'application/json';
    }

    if (this.authToken) {
      headers['Authorization'] = `Bearer ${this.authToken}`;
    }

    return headers;
  }

  /**
   * Set authentication token
   */
  public setAuthToken(token: string): void {
    this.authToken = token;
    localStorage.setItem('authToken', token);
  }

  /**
   * Get current authentication token
   */
  public getAuthToken(): string | null {
    return this.authToken;
  }

  /**
   * Check if user is authenticated
   */
  public isAuthenticated(): boolean {
    return !!this.authToken;
  }

  /**
   * Clear authentication token
   */
  public clearAuthToken(): void {
    this.authToken = null;
    localStorage.removeItem('authToken');
  }

  /**
   * Create a test token for development
   */
  public createTestToken(): string {
    // This is a simple test token for development
    // In production, this should come from the backend
    const testToken = 'test_token_' + Date.now();
    this.setAuthToken(testToken);
    return testToken;
  }

  /**
   * Initialize authentication for development
   */
  public initializeForDevelopment(): void {
    if (!this.isAuthenticated()) {
      console.log('Creating test authentication token for development');
      this.createTestToken();
    } else {
      console.log('Authentication already initialized with token:', this.authToken);
    }
  }
  
  /**
   * Force initialize with a specific test token
   */
  public forceInitializeWithToken(token?: string): void {
    const testToken = token || 'test_token_' + Date.now();
    console.log('Force initializing with token:', testToken);
    this.setAuthToken(testToken);
  }
}

export const ps4AuthService = PS4AuthService.getInstance(); 