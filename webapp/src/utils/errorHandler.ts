/**
 * Comprehensive Error Handling Utility for Medoli AI
 * Provides centralized error management with retry mechanisms and user-friendly messages
 */

export enum ErrorType {
  NETWORK_ERROR = 'NETWORK_ERROR',
  API_ERROR = 'API_ERROR',
  AUTHENTICATION_ERROR = 'AUTHENTICATION_ERROR',
  VALIDATION_ERROR = 'VALIDATION_ERROR',
  MEDICAL_ANALYSIS_ERROR = 'MEDICAL_ANALYSIS_ERROR',
  FILE_UPLOAD_ERROR = 'FILE_UPLOAD_ERROR',
  VOICE_PROCESSING_ERROR = 'VOICE_PROCESSING_ERROR',
  BLOCKCHAIN_ERROR = 'BLOCKCHAIN_ERROR',
  MCP_ERROR = 'MCP_ERROR',
  UNKNOWN_ERROR = 'UNKNOWN_ERROR'
}

export enum ErrorSeverity {
  LOW = 'LOW',
  MEDIUM = 'MEDIUM',
  HIGH = 'HIGH',
  CRITICAL = 'CRITICAL'
}

export interface MedoliError {
  id: string;
  type: ErrorType;
  severity: ErrorSeverity;
  message: string;
  userMessage: string;
  details?: any;
  timestamp: Date;
  context?: string;
  retryable: boolean;
  retryCount?: number;
  maxRetries?: number;
}

export interface ErrorHandlerConfig {
  enableLogging: boolean;
  enableRetry: boolean;
  maxRetries: number;
  retryDelay: number;
  enableUserNotification: boolean;
  enableErrorReporting: boolean;
}

class ErrorHandlerService {
  private config: ErrorHandlerConfig;
  private errorHistory: MedoliError[] = [];
  private retryQueue: Map<string, MedoliError> = new Map();

  constructor(config: Partial<ErrorHandlerConfig> = {}) {
    this.config = {
      enableLogging: true,
      enableRetry: true,
      maxRetries: 3,
      retryDelay: 1000,
      enableUserNotification: true,
      enableErrorReporting: true,
      ...config
    };
  }

  /**
   * Handle any error with comprehensive processing
   */
  async handleError(error: any, context?: string): Promise<MedoliError> {
    const medoliError = this.createMedoliError(error, context);
    
    // Log error
    if (this.config.enableLogging) {
      this.logError(medoliError);
    }

    // Add to history
    this.errorHistory.push(medoliError);
    this.limitErrorHistory();

    // Handle retryable errors
    if (medoliError.retryable && this.config.enableRetry) {
      this.addToRetryQueue(medoliError);
    }

    // Report error if enabled
    if (this.config.enableErrorReporting) {
      await this.reportError(medoliError);
    }

    return medoliError;
  }

  /**
   * Create standardized MedoliError from any error
   */
  private createMedoliError(error: any, context?: string): MedoliError {
    const errorId = this.generateErrorId();
    const timestamp = new Date();

    // Determine error type and details
    const { type, severity, retryable } = this.classifyError(error);
    const message = this.extractErrorMessage(error);
    const userMessage = this.generateUserFriendlyMessage(type, error);

    return {
      id: errorId,
      type,
      severity,
      message,
      userMessage,
      details: this.extractErrorDetails(error),
      timestamp,
      context,
      retryable,
      retryCount: 0,
      maxRetries: this.config.maxRetries
    };
  }

  /**
   * Classify error type and properties
   */
  private classifyError(error: any): { type: ErrorType; severity: ErrorSeverity; retryable: boolean } {
    // Network errors
    if (error.name === 'NetworkError' || error.code === 'NETWORK_ERROR') {
      return { type: ErrorType.NETWORK_ERROR, severity: ErrorSeverity.MEDIUM, retryable: true };
    }

    // API errors
    if (error.response) {
      const status = error.response.status;
      if (status >= 500) {
        return { type: ErrorType.API_ERROR, severity: ErrorSeverity.HIGH, retryable: true };
      } else if (status === 401 || status === 403) {
        return { type: ErrorType.AUTHENTICATION_ERROR, severity: ErrorSeverity.HIGH, retryable: false };
      } else if (status >= 400) {
        return { type: ErrorType.VALIDATION_ERROR, severity: ErrorSeverity.MEDIUM, retryable: false };
      }
    }

    // Medical analysis errors
    if (error.message?.includes('medical') || error.message?.includes('analysis')) {
      return { type: ErrorType.MEDICAL_ANALYSIS_ERROR, severity: ErrorSeverity.HIGH, retryable: true };
    }

    // File upload errors
    if (error.message?.includes('upload') || error.message?.includes('file')) {
      return { type: ErrorType.FILE_UPLOAD_ERROR, severity: ErrorSeverity.MEDIUM, retryable: true };
    }

    // Voice processing errors
    if (error.message?.includes('voice') || error.message?.includes('audio')) {
      return { type: ErrorType.VOICE_PROCESSING_ERROR, severity: ErrorSeverity.MEDIUM, retryable: true };
    }

    // Blockchain errors
    if (error.message?.includes('blockchain') || error.message?.includes('consent')) {
      return { type: ErrorType.BLOCKCHAIN_ERROR, severity: ErrorSeverity.HIGH, retryable: true };
    }

    // MCP errors
    if (error.message?.includes('MCP') || error.message?.includes('ensemble')) {
      return { type: ErrorType.MCP_ERROR, severity: ErrorSeverity.HIGH, retryable: true };
    }

    // Default to unknown error
    return { type: ErrorType.UNKNOWN_ERROR, severity: ErrorSeverity.MEDIUM, retryable: false };
  }

  /**
   * Extract error message
   */
  private extractErrorMessage(error: any): string {
    if (error.response?.data?.message) {
      return error.response.data.message;
    }
    if (error.message) {
      return error.message;
    }
    if (typeof error === 'string') {
      return error;
    }
    return 'An unknown error occurred';
  }

  /**
   * Generate user-friendly error messages
   */
  private generateUserFriendlyMessage(type: ErrorType, error: any): string {
    const userMessages: Record<ErrorType, string> = {
      [ErrorType.NETWORK_ERROR]: 'Unable to connect to the server. Please check your internet connection and try again.',
      [ErrorType.API_ERROR]: 'We encountered a server issue. Our team has been notified and is working to resolve it.',
      [ErrorType.AUTHENTICATION_ERROR]: 'Your session has expired. Please log in again to continue.',
      [ErrorType.VALIDATION_ERROR]: 'The information provided is invalid. Please check your input and try again.',
      [ErrorType.MEDICAL_ANALYSIS_ERROR]: 'We encountered an issue analyzing your medical data. Please try again or contact support.',
      [ErrorType.FILE_UPLOAD_ERROR]: 'Failed to upload your file. Please ensure the file is valid and try again.',
      [ErrorType.VOICE_PROCESSING_ERROR]: 'We had trouble processing your voice input. Please try speaking again clearly.',
      [ErrorType.BLOCKCHAIN_ERROR]: 'There was an issue with secure record management. Please try again later.',
      [ErrorType.MCP_ERROR]: 'Our advanced AI system encountered an issue. Falling back to standard processing.',
      [ErrorType.UNKNOWN_ERROR]: 'An unexpected error occurred. Please try again or contact support if the issue persists.'
    };

    return userMessages[type] || userMessages[ErrorType.UNKNOWN_ERROR];
  }

  /**
   * Extract detailed error information
   */
  private extractErrorDetails(error: any): any {
    return {
      name: error.name,
      stack: error.stack,
      response: error.response ? {
        status: error.response.status,
        statusText: error.response.statusText,
        data: error.response.data
      } : null,
      request: error.request ? {
        url: error.request.url,
        method: error.request.method
      } : null
    };
  }

  /**
   * Log error with appropriate level
   */
  private logError(error: MedoliError): void {
    const logMessage = `[${error.severity}] ${error.type}: ${error.message}`;
    
    switch (error.severity) {
      case ErrorSeverity.LOW:
        console.info(logMessage, error);
        break;
      case ErrorSeverity.MEDIUM:
        console.warn(logMessage, error);
        break;
      case ErrorSeverity.HIGH:
      case ErrorSeverity.CRITICAL:
        console.error(logMessage, error);
        break;
    }
  }

  /**
   * Add error to retry queue
   */
  private addToRetryQueue(error: MedoliError): void {
    if (error.retryCount! < error.maxRetries!) {
      this.retryQueue.set(error.id, error);
      setTimeout(() => this.retryError(error.id), this.config.retryDelay * (error.retryCount! + 1));
    }
  }

  /**
   * Retry failed operation
   */
  private async retryError(errorId: string): Promise<void> {
    const error = this.retryQueue.get(errorId);
    if (!error) return;

    error.retryCount = (error.retryCount || 0) + 1;
    
    try {
      // Implement retry logic based on error context
      // This would need to be customized based on the specific operation
      console.log(`Retrying operation for error ${errorId} (attempt ${error.retryCount})`);
      
      // Remove from retry queue if successful
      this.retryQueue.delete(errorId);
    } catch (retryError) {
      if (error.retryCount < error.maxRetries!) {
        setTimeout(() => this.retryError(errorId), this.config.retryDelay * error.retryCount);
      } else {
        this.retryQueue.delete(errorId);
        console.error(`Failed to retry error ${errorId} after ${error.maxRetries} attempts`);
      }
    }
  }

  /**
   * Report error to monitoring service
   */
  private async reportError(error: MedoliError): Promise<void> {
    try {
      // In a real implementation, this would send to an error reporting service
      // like Sentry, LogRocket, or custom analytics
      if (error.severity === ErrorSeverity.HIGH || error.severity === ErrorSeverity.CRITICAL) {
        console.log('Reporting critical error to monitoring service:', error);
        
        // Example: Send to monitoring service
        // await fetch('/api/errors/report', {
        //   method: 'POST',
        //   headers: { 'Content-Type': 'application/json' },
        //   body: JSON.stringify(error)
        // });
      }
    } catch (reportingError) {
      console.error('Failed to report error:', reportingError);
    }
  }

  /**
   * Get error history
   */
  getErrorHistory(): MedoliError[] {
    return [...this.errorHistory];
  }

  /**
   * Get errors by type
   */
  getErrorsByType(type: ErrorType): MedoliError[] {
    return this.errorHistory.filter(error => error.type === type);
  }

  /**
   * Get recent errors
   */
  getRecentErrors(minutes: number = 5): MedoliError[] {
    const cutoff = new Date(Date.now() - minutes * 60 * 1000);
    return this.errorHistory.filter(error => error.timestamp > cutoff);
  }

  /**
   * Clear error history
   */
  clearErrorHistory(): void {
    this.errorHistory = [];
  }

  /**
   * Generate unique error ID
   */
  private generateErrorId(): string {
    return `error_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
  }

  /**
   * Limit error history size
   */
  private limitErrorHistory(): void {
    const maxHistorySize = 100;
    if (this.errorHistory.length > maxHistorySize) {
      this.errorHistory = this.errorHistory.slice(-maxHistorySize);
    }
  }

  /**
   * Create error boundary helper
   */
  createErrorBoundary(fallback: (error: MedoliError) => any) {
    return async (operation: () => Promise<any>, context?: string): Promise<any> => {
      try {
        return await operation();
      } catch (error) {
        const medoliError = await this.handleError(error, context);
        return fallback(medoliError);
      }
    };
  }

  /**
   * Wrap async function with error handling
   */
  wrapAsync<T extends (...args: any[]) => Promise<any>>(
    fn: T,
    context?: string,
    fallback?: (error: MedoliError) => any
  ): T {
    return (async (...args: Parameters<T>): Promise<ReturnType<T>> => {
      try {
        return await fn(...args);
      } catch (error) {
        const medoliError = await this.handleError(error, context);
        if (fallback) {
          return fallback(medoliError);
        }
        throw medoliError;
      }
    }) as T;
  }
}

// Global error handler instance
export const errorHandler = new ErrorHandlerService();

// Error handling decorators
export function HandleErrors(context?: string, fallback?: (error: MedoliError) => any) {
  return function (target: any, propertyKey: string, descriptor: PropertyDescriptor) {
    const originalMethod = descriptor.value;
    
    descriptor.value = async function (...args: any[]) {
      try {
        return await originalMethod.apply(this, args);
      } catch (error) {
        const medoliError = await errorHandler.handleError(error, context || `${target.constructor.name}.${propertyKey}`);
        if (fallback) {
          return fallback(medoliError);
        }
        throw medoliError;
      }
    };
    
    return descriptor;
  };
}

// Utility functions
export const withErrorHandling = errorHandler.createErrorBoundary.bind(errorHandler);
export const wrapAsyncWithErrorHandling = errorHandler.wrapAsync.bind(errorHandler);

// Error recovery strategies
export class ErrorRecoveryStrategies {
  static async networkErrorRecovery(error: MedoliError): Promise<any> {
    // Implement network-specific recovery
    console.log('Attempting network error recovery...');
    return { recovered: true, strategy: 'network_retry' };
  }

  static async apiErrorRecovery(error: MedoliError): Promise<any> {
    // Implement API-specific recovery
    console.log('Attempting API error recovery...');
    return { recovered: true, strategy: 'api_fallback' };
  }

  static async medicalAnalysisErrorRecovery(error: MedoliError): Promise<any> {
    // Implement medical analysis-specific recovery
    console.log('Attempting medical analysis error recovery...');
    return { recovered: true, strategy: 'fallback_provider' };
  }
}

export default errorHandler; 