const API_BASE_URL = (window as any).__REACT_APP_API_URL__ || 'http://localhost:8000';

export interface NetworkTestResult {
  test: string;
  success: boolean;
  response?: any;
  error?: string;
  duration: number;
  timestamp: Date;
}

export class NetworkTestService {
  private static instance: NetworkTestService;

  private constructor() {}

  public static getInstance(): NetworkTestService {
    if (!NetworkTestService.instance) {
      NetworkTestService.instance = new NetworkTestService();
    }
    return NetworkTestService.instance;
  }

  public async runAllTests(): Promise<NetworkTestResult[]> {
    const results: NetworkTestResult[] = [];
    
    // Test basic connectivity
    results.push(await this.testBasicConnectivity());
    
    // Test health endpoint
    results.push(await this.testHealthEndpoint());
    
    // Test CORS
    results.push(await this.testCORS());
    
    // Test upload endpoint availability
    results.push(await this.testUploadEndpointAvailability());

    return results;
  }

  private async testBasicConnectivity(): Promise<NetworkTestResult> {
    const startTime = Date.now();
    const timestamp = new Date();
    
    try {
      console.log('Testing basic connectivity to:', API_BASE_URL);
      
      const response = await fetch(`${API_BASE_URL}/health`, {
        method: 'GET',
        mode: 'cors',
      });

      const duration = Date.now() - startTime;
      
      if (response.ok) {
        const data = await response.json();
        return {
          test: 'Basic Connectivity',
          success: true,
          response: data,
          duration,
          timestamp
        };
      } else {
        return {
          test: 'Basic Connectivity',
          success: false,
          error: `HTTP ${response.status}: ${response.statusText}`,
          duration,
          timestamp
        };
      }
    } catch (error) {
      const duration = Date.now() - startTime;
      return {
        test: 'Basic Connectivity',
        success: false,
        error: error instanceof Error ? error.message : 'Unknown error',
        duration,
        timestamp
      };
    }
  }

  private async testHealthEndpoint(): Promise<NetworkTestResult> {
    const startTime = Date.now();
    const timestamp = new Date();
    
    try {
      console.log('Testing health endpoint');
      
      const response = await fetch(`${API_BASE_URL}/health`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      const duration = Date.now() - startTime;
      
      if (response.ok) {
        const data = await response.json();
        return {
          test: 'Health Endpoint',
          success: true,
          response: data,
          duration,
          timestamp
        };
      } else {
        return {
          test: 'Health Endpoint',
          success: false,
          error: `HTTP ${response.status}: ${response.statusText}`,
          duration,
          timestamp
        };
      }
    } catch (error) {
      const duration = Date.now() - startTime;
      return {
        test: 'Health Endpoint',
        success: false,
        error: error instanceof Error ? error.message : 'Unknown error',
        duration,
        timestamp
      };
    }
  }

  private async testCORS(): Promise<NetworkTestResult> {
    const startTime = Date.now();
    const timestamp = new Date();
    
    try {
      console.log('Testing CORS support');
      
      const response = await fetch(`${API_BASE_URL}/health`, {
        method: 'OPTIONS',
        mode: 'cors',
      });

      const duration = Date.now() - startTime;
      
      return {
        test: 'CORS Support',
        success: response.ok,
        response: {
          status: response.status,
          headers: Object.fromEntries(response.headers.entries())
        },
        duration,
        timestamp
      };
    } catch (error) {
      const duration = Date.now() - startTime;
      return {
        test: 'CORS Support',
        success: false,
        error: error instanceof Error ? error.message : 'Unknown error',
        duration,
        timestamp
      };
    }
  }

  private async testUploadEndpointAvailability(): Promise<NetworkTestResult> {
    const startTime = Date.now();
    const timestamp = new Date();
    
    try {
      console.log('Testing upload endpoint availability');
      
      // Test with OPTIONS to check if endpoint exists
      const response = await fetch(`${API_BASE_URL}/api/v1/ps4-ps5-ps6/ps4/upload`, {
        method: 'OPTIONS',
        mode: 'cors',
      });

      const duration = Date.now() - startTime;
      
      return {
        test: 'Upload Endpoint Availability',
        success: response.status !== 404,
        response: {
          status: response.status,
          statusText: response.statusText
        },
        duration,
        timestamp
      };
    } catch (error) {
      const duration = Date.now() - startTime;
      return {
        test: 'Upload Endpoint Availability',
        success: false,
        error: error instanceof Error ? error.message : 'Unknown error',
        duration,
        timestamp
      };
    }
  }

  public logNetworkTestResults(results: NetworkTestResult[]): void {
    console.group('Network Test Results');
    results.forEach(result => {
      console.log(`\n${result.test}:`);
      console.log(`  Success: ${result.success}`);
      console.log(`  Duration: ${result.duration}ms`);
      console.log(`  Timestamp: ${result.timestamp.toISOString()}`);
      if (result.response) {
        console.log(`  Response:`, result.response);
      }
      if (result.error) {
        console.error(`  Error: ${result.error}`);
      }
    });
    console.groupEnd();
  }
}

export const networkTestService = NetworkTestService.getInstance();
export default networkTestService; 