const API_BASE_URL = (window as any).__REACT_APP_API_URL__ || 'http://localhost:8000';

export interface UploadDebugInfo {
  endpoint: string;
  success: boolean;
  response?: any;
  error?: string;
  timestamp: Date;
}

export class UploadDebugService {
  private static instance: UploadDebugService;

  private constructor() {}

  public static getInstance(): UploadDebugService {
    if (!UploadDebugService.instance) {
      UploadDebugService.instance = new UploadDebugService();
    }
    return UploadDebugService.instance;
  }

  public async testAllUploadEndpoints(): Promise<UploadDebugInfo[]> {
    const results: UploadDebugInfo[] = [];
    const testFile = new File(['Test content'], 'test.txt', { type: 'text/plain' });

    // Test endpoints
    const endpoints = [
      '/api/v1/ps4-ps5-ps6/ps4/upload',
      '/api/v1/ps4-ps5-ps6/ps4/upload/document',
      '/api/enhanced-rag/upload-document',
      '/upload'
    ];

    for (const endpoint of endpoints) {
      const result = await this.testUploadEndpoint(endpoint, testFile);
      results.push(result);
    }

    return results;
  }

  private async testUploadEndpoint(endpoint: string, file: File): Promise<UploadDebugInfo> {
    const timestamp = new Date();
    
    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('type', 'text');
      formData.append('userId', 'demo-user');

      const response = await fetch(`${API_BASE_URL}${endpoint}`, {
        method: 'POST',
        body: formData,
      });

      const responseData = await response.json();

      return {
        endpoint,
        success: response.ok,
        response: responseData,
        timestamp
      };

    } catch (error) {
      return {
        endpoint,
        success: false,
        error: error instanceof Error ? error.message : 'Unknown error',
        timestamp
      };
    }
  }

  public async testSpecificFileUpload(filename: string, content: string): Promise<UploadDebugInfo[]> {
    const results: UploadDebugInfo[] = [];
    const testFile = new File([content], filename, { type: 'text/plain' });

    // Test the main upload endpoint
    const result = await this.testUploadEndpoint('/api/v1/ps4-ps5-ps6/ps4/upload', testFile);
    results.push(result);

    return results;
  }

  public logUploadDebugInfo(info: UploadDebugInfo[]): void {
    console.group('Upload Debug Information');
    info.forEach(item => {
      console.log(`Endpoint: ${item.endpoint}`);
      console.log(`Success: ${item.success}`);
      console.log(`Timestamp: ${item.timestamp.toISOString()}`);
      if (item.response) {
        console.log('Response:', item.response);
      }
      if (item.error) {
        console.error('Error:', item.error);
      }
      console.log('---');
    });
    console.groupEnd();
  }
}

export const uploadDebugService = UploadDebugService.getInstance();
export default uploadDebugService; 