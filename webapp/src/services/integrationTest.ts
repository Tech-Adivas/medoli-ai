import { AIService } from './aiService';
import { WebSocketService } from './websocketService';
import { VoiceService } from './voiceService';
import unifiedServiceManager from './unifiedServiceManager';
import { langchainService } from './langchainService';

export interface TestResult {
  service: string;
  status: 'passed' | 'failed' | 'skipped';
  message: string;
  duration: number;
  error?: string;
}

export interface IntegrationTestReport {
  timestamp: Date;
  totalTests: number;
  passedTests: number;
  failedTests: number;
  skippedTests: number;
  results: TestResult[];
  overallStatus: 'success' | 'partial' | 'failed';
  summary: string;
}

export class IntegrationTest {
  private results: TestResult[] = [];

  async runAllTests(): Promise<IntegrationTestReport> {
    const startTime = Date.now();

    try {
      // Initialize unified service manager
      await unifiedServiceManager.initialize();

      // Run all tests in sequence
      await this.testUnifiedServiceManager();
      await this.testAIService();
      await this.testWebSocketService();
      await this.testVoiceService();
      await this.testLangChainService();
      await this.testRAGService();
      await this.testSymptomAnalysis();
      await this.testMessageSending();
      await this.testLanguageDetection();
      await this.testFileUpload();

      return this.generateReport(Date.now() - startTime);
    } catch (error) {
      console.error('Integration tests failed:', error);
      this.results.push({
        service: 'Integration Tests',
        status: 'failed',
        message: 'Integration tests failed to complete',
        duration: Date.now() - startTime,
        error: error instanceof Error ? error.message : 'Unknown error'
      });
      return this.generateReport(Date.now() - startTime);
    }
  }

  private async testUnifiedServiceManager(): Promise<void> {
    const startTime = Date.now();
    try {
      const status = unifiedServiceManager.getStatus();
      
      if (status.ai && status.websocket) {
        this.results.push({
          service: 'Unified Service Manager',
          status: 'passed',
          message: 'Service manager initialized successfully',
          duration: Date.now() - startTime
        });
      } else {
        this.results.push({
          service: 'Unified Service Manager',
          status: 'failed',
          message: 'Some services failed to initialize',
          duration: Date.now() - startTime
        });
      }
    } catch (error) {
      this.results.push({
        service: 'Unified Service Manager',
        status: 'failed',
        message: 'Failed to initialize service manager',
        duration: Date.now() - startTime,
        error: error instanceof Error ? error.message : 'Unknown error'
      });
    }
  }

  private async testAIService(): Promise<void> {
    const startTime = Date.now();
    try {
      const aiService = AIService.getInstance();
      const response = await aiService.sendMessage('Hello, this is a test message', 'en');
      
      if (response && response.response) {
        this.results.push({
          service: 'AI Service',
          status: 'passed',
          message: 'Successfully sent and received message',
          duration: Date.now() - startTime
        });
      } else {
        this.results.push({
          service: 'AI Service',
          status: 'failed',
          message: 'No response received',
          duration: Date.now() - startTime
        });
      }
    } catch (error) {
      this.results.push({
        service: 'AI Service',
        status: 'failed',
        message: 'Failed to send message',
        duration: Date.now() - startTime,
        error: error instanceof Error ? error.message : 'Unknown error'
      });
    }
  }

  private async testWebSocketService(): Promise<void> {
    const startTime = Date.now();
    try {
      const wsService = new WebSocketService({
        url: 'ws://localhost:8000/api/v1/ps4-ps5-ps6/ps4/ws',
        reconnectAttempts: 5,
        reconnectDelay: 1000,
      });
      await wsService.connect();
      
      if (wsService.isConnected()) {
        this.results.push({
          service: 'WebSocket Service',
          status: 'passed',
          message: 'Successfully connected to WebSocket',
          duration: Date.now() - startTime
        });
        wsService.disconnect();
      } else {
        this.results.push({
          service: 'WebSocket Service',
          status: 'failed',
          message: 'Failed to connect to WebSocket',
          duration: Date.now() - startTime
        });
      }
    } catch (error) {
      this.results.push({
        service: 'WebSocket Service',
        status: 'failed',
        message: 'WebSocket connection failed',
        duration: Date.now() - startTime,
        error: error instanceof Error ? error.message : 'Unknown error'
      });
    }
  }

  private async testVoiceService(): Promise<void> {
    const startTime = Date.now();
    try {
      const voiceService = new VoiceService();
      
      // Check if voice service is supported
      if (voiceService.isRecognitionSupported()) {
        this.results.push({
          service: 'Voice Service',
          status: 'passed',
          message: 'Voice service initialized successfully',
          duration: Date.now() - startTime
        });
      } else {
        this.results.push({
          service: 'Voice Service',
          status: 'skipped',
          message: 'Voice service not supported in this browser',
          duration: Date.now() - startTime
        });
      }
    } catch (error) {
      this.results.push({
        service: 'Voice Service',
        status: 'failed',
        message: 'Voice service initialization failed',
        duration: Date.now() - startTime,
        error: error instanceof Error ? error.message : 'Unknown error'
      });
    }
  }

  private async testLangChainService(): Promise<void> {
    const startTime = Date.now();
    try {
      const status = await langchainService.getServiceStatus();
      
      if (status.langchain_available) {
        this.results.push({
          service: 'LangChain Service',
          status: 'passed',
          message: 'LangChain service is available',
          duration: Date.now() - startTime
        });
      } else {
        this.results.push({
          service: 'LangChain Service',
          status: 'failed',
          message: 'LangChain service is not available',
          duration: Date.now() - startTime
        });
      }
    } catch (error) {
      this.results.push({
        service: 'LangChain Service',
        status: 'failed',
        message: 'Failed to check LangChain service status',
        duration: Date.now() - startTime,
        error: error instanceof Error ? error.message : 'Unknown error'
      });
    }
  }

  private async testRAGService(): Promise<void> {
    const startTime = Date.now();
    try {
      const aiService = AIService.getInstance();
      const response = await aiService.analyzeMedicalText({
        text: 'Test medical text for RAG analysis',
        analysisType: 'general'
      });
      
      if (response && response.id) {
        this.results.push({
          service: 'RAG Service',
          status: 'passed',
          message: 'Successfully analyzed medical text',
          duration: Date.now() - startTime
        });
      } else {
        this.results.push({
          service: 'RAG Service',
          status: 'failed',
          message: 'No analysis results received',
          duration: Date.now() - startTime
        });
      }
    } catch (error) {
      this.results.push({
        service: 'RAG Service',
        status: 'failed',
        message: 'Failed to analyze medical text',
        duration: Date.now() - startTime,
        error: error instanceof Error ? error.message : 'Unknown error'
      });
    }
  }

  private async testSymptomAnalysis(): Promise<void> {
    const startTime = Date.now();
    try {
      const aiService = AIService.getInstance();
      const response = await aiService.analyzeSymptoms({
        symptoms: ['headache', 'fever'],
        patientContext: { age: 30, gender: 'unknown' }
      });
      
      if (response && response.symptoms) {
        this.results.push({
          service: 'Symptom Analysis',
          status: 'passed',
          message: 'Successfully analyzed symptoms',
          duration: Date.now() - startTime
        });
      } else {
        this.results.push({
          service: 'Symptom Analysis',
          status: 'failed',
          message: 'No analysis results received',
          duration: Date.now() - startTime
        });
      }
    } catch (error) {
      this.results.push({
        service: 'Symptom Analysis',
        status: 'failed',
        message: 'Failed to analyze symptoms',
        duration: Date.now() - startTime,
        error: error instanceof Error ? error.message : 'Unknown error'
      });
    }
  }

  private async testMessageSending(): Promise<void> {
    const startTime = Date.now();
    try {
      const aiService = AIService.getInstance();
      const response = await aiService.sendChatMessage({
        message: 'Test message',
        context: 'Testing message sending'
      });
      
      if (response && response.response) {
        this.results.push({
          service: 'Message Sending',
          status: 'passed',
          message: 'Successfully sent and received message',
          duration: Date.now() - startTime
        });
      } else {
        this.results.push({
          service: 'Message Sending',
          status: 'failed',
          message: 'No response received',
          duration: Date.now() - startTime
        });
      }
    } catch (error) {
      this.results.push({
        service: 'Message Sending',
        status: 'failed',
        message: 'Failed to send message',
        duration: Date.now() - startTime,
        error: error instanceof Error ? error.message : 'Unknown error'
      });
    }
  }

  private async testLanguageDetection(): Promise<void> {
    const startTime = Date.now();
    try {
      const aiService = AIService.getInstance();
      const response = await aiService.analyzeMedicalText({
        text: 'Test text for language detection',
        analysisType: 'language'
      });
      
      if (response && response.id) {
        this.results.push({
          service: 'Language Detection',
          status: 'passed',
          message: 'Successfully detected language',
          duration: Date.now() - startTime
        });
      } else {
        this.results.push({
          service: 'Language Detection',
          status: 'failed',
          message: 'No language detection results',
          duration: Date.now() - startTime
        });
      }
    } catch (error) {
      this.results.push({
        service: 'Language Detection',
        status: 'failed',
        message: 'Failed to detect language',
        duration: Date.now() - startTime,
        error: error instanceof Error ? error.message : 'Unknown error'
      });
    }
  }

  private async testFileUpload(): Promise<void> {
    const startTime = Date.now();
    try {
      const aiService = AIService.getInstance();
      const testFile = new File(['test content'], 'test.txt', { type: 'text/plain' });
      const response = await aiService.uploadFile(testFile, 'text');
      
      if (response && response.success) {
        this.results.push({
          service: 'File Upload',
          status: 'passed',
          message: `Successfully uploaded file: ${response.filename}`,
          duration: Date.now() - startTime
        });
      } else {
        this.results.push({
          service: 'File Upload',
          status: 'failed',
          message: response?.message || 'File upload failed',
          duration: Date.now() - startTime,
          error: response?.error || 'Unknown error'
        });
      }
    } catch (error) {
      this.results.push({
        service: 'File Upload',
        status: 'failed',
        message: 'Failed to upload file',
        duration: Date.now() - startTime,
        error: error instanceof Error ? error.message : 'Unknown error'
      });
    }
  }

  private generateReport(totalDuration: number): IntegrationTestReport {
    const passedTests = this.results.filter(r => r.status === 'passed').length;
    const failedTests = this.results.filter(r => r.status === 'failed').length;
    const skippedTests = this.results.filter(r => r.status === 'skipped').length;
    const totalTests = this.results.length;

    let overallStatus: 'success' | 'partial' | 'failed';
    if (failedTests === 0) {
      overallStatus = 'success';
    } else if (passedTests > 0) {
      overallStatus = 'partial';
    } else {
      overallStatus = 'failed';
    }

    const summary = `Integration Tests Summary:
      Total Tests: ${totalTests}
      Passed: ${passedTests}
      Failed: ${failedTests}
      Skipped: ${skippedTests}
      Duration: ${totalDuration}ms
      Status: ${overallStatus}`;

    return {
      timestamp: new Date(),
      totalTests,
      passedTests,
      failedTests,
      skippedTests,
      results: this.results,
      overallStatus,
      summary
    };
  }

  static async runTestsAndLog(): Promise<void> {
    const test = new IntegrationTest();
    const report = await test.runAllTests();
    console.log(report.summary);
    console.log('\nDetailed Results:');
    report.results.forEach(result => {
      console.log(`\n${result.service}:`);
      console.log(`  Status: ${result.status}`);
      console.log(`  Message: ${result.message}`);
      console.log(`  Duration: ${result.duration}ms`);
      if (result.error) {
        console.log(`  Error: ${result.error}`);
      }
    });
  }
}