const API_BASE_URL = (window as any).__REACT_APP_API_URL__ || 'http://localhost:8000';

export interface BackendStatus {
  isConnected: boolean;
  healthStatus?: any;
  error?: string;
  timestamp: Date;
}

export class BackendTestService {
  private static instance: BackendTestService;

  private constructor() {}

  public static getInstance(): BackendTestService {
    if (!BackendTestService.instance) {
      BackendTestService.instance = new BackendTestService();
    }
    return BackendTestService.instance;
  }

  public async testBackendConnection(): Promise<BackendStatus> {
    const timestamp = new Date();
    
    try {
      // Test health endpoint
      const healthResponse = await fetch(`${API_BASE_URL}/health`);
      
      if (!healthResponse.ok) {
        return {
          isConnected: false,
          error: `Health check failed: ${healthResponse.status} ${healthResponse.statusText}`,
          timestamp
        };
      }

      const healthData = await healthResponse.json();
      
      // Test chat endpoint
      const chatResponse = await fetch(`${API_BASE_URL}/api/v1/ps4-ps5-ps6/ps4/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          message: 'Test connection',
          context: 'Backend connectivity test'
        }),
      });

      if (!chatResponse.ok) {
        return {
          isConnected: false,
          healthStatus: healthData,
          error: `Chat endpoint failed: ${chatResponse.status} ${chatResponse.statusText}`,
          timestamp
        };
      }

      return {
        isConnected: true,
        healthStatus: healthData,
        timestamp
      };

    } catch (error) {
      return {
        isConnected: false,
        error: error instanceof Error ? error.message : 'Unknown connection error',
        timestamp
      };
    }
  }

  public async testKnowledgeSources(): Promise<any> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/v1/ps4-ps5-ps6/ps4/sources`);
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('Failed to fetch knowledge sources:', error);
      return {
        status: 'error',
        sources: [],
        error: error instanceof Error ? error.message : 'Unknown error'
      };
    }
  }

  public async testSearchEndpoint(query: string = 'test'): Promise<any> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/v1/ps4-ps5-ps6/ps4/search`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          query,
          category: 'all',
          max_results: 5
        }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('Failed to test search endpoint:', error);
      return {
        status: 'error',
        results: [],
        error: error instanceof Error ? error.message : 'Unknown error'
      };
    }
  }

  public async testFileUpload(): Promise<any> {
    try {
      // Create a test file
      const testContent = 'Test file content for upload testing';
      const testFile = new File([testContent], 'test_upload.txt', { type: 'text/plain' });
      
      const formData = new FormData();
      formData.append('file', testFile);
      formData.append('type', 'text');
      formData.append('userId', 'demo-user');

      const response = await fetch(`${API_BASE_URL}/api/v1/ps4-ps5-ps6/ps4/upload`, {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('Failed to test file upload:', error);
      return {
        success: false,
        error: error instanceof Error ? error.message : 'Unknown error'
      };
    }
  }
}

export const backendTestService = BackendTestService.getInstance();
export default backendTestService; 