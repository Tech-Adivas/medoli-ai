import { FileUploadResponse, MedicalReport, ReportType } from '../types';

const API_BASE_URL = (window as any).__REACT_APP_API_URL__ || 'http://localhost:8000';

export class FileService {
  async uploadFile(file: File, fileType: string): Promise<FileUploadResponse> {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('file_type', fileType);

    const token = localStorage.getItem('authToken');
    const headers: Record<string, string> = {};

    if (token) {
      headers.Authorization = `Bearer ${token}`;
    }

    const response = await fetch(`${API_BASE_URL}/files/upload`, {
      method: 'POST',
      headers,
      body: formData,
    });

    if (!response.ok) {
      throw new Error(`File upload failed: ${response.statusText}`);
    }

    return response.json();
  }

  // Medical Report Analysis
  async analyzeMedicalReport(file: File, reportType: ReportType): Promise<MedicalReport> {
    const formData = new FormData();
    formData.append('report', file);
    formData.append('report_type', reportType);
    formData.append('language', 'en'); // Default, can be made dynamic

    const token = localStorage.getItem('authToken');
    const headers: Record<string, string> = {};

    if (token) {
      headers.Authorization = `Bearer ${token}`;
    }

    const response = await fetch(`${API_BASE_URL}/medical/analyze-report`, {
      method: 'POST',
      headers,
      body: formData,
    });

    if (!response.ok) {
      throw new Error(`Report analysis failed: ${response.statusText}`);
    }

    return response.json();
  }

  // Blood Report Analysis
  async analyzeBloodReport(file: File): Promise<MedicalReport> {
    return this.analyzeMedicalReport(file, 'blood');
  }

  // Urine Report Analysis
  async analyzeUrineReport(file: File): Promise<MedicalReport> {
    return this.analyzeMedicalReport(file, 'urine');
  }

  // Sugar/Glucose Report Analysis
  async analyzeSugarReport(file: File): Promise<MedicalReport> {
    return this.analyzeMedicalReport(file, 'sugar');
  }

  // X-Ray Analysis
  async analyzeXRay(file: File): Promise<MedicalReport> {
    return this.analyzeMedicalReport(file, 'xray');
  }

  // ECG Analysis
  async analyzeECG(file: File): Promise<MedicalReport> {
    return this.analyzeMedicalReport(file, 'ecg');
  }

  async analyzeMedicalImage(file: File, imageType: string = 'general'): Promise<any> {
    const formData = new FormData();
    formData.append('image', file);
    formData.append('image_type', imageType);

    const token = localStorage.getItem('authToken');
    const headers: Record<string, string> = {};

    if (token) {
      headers.Authorization = `Bearer ${token}`;
    }

    const response = await fetch(`${API_BASE_URL}/medical/analyze-image`, {
      method: 'POST',
      headers,
      body: formData,
    });

    if (!response.ok) {
      throw new Error(`Image analysis failed: ${response.statusText}`);
    }

    return response.json();
  }

  // Camera capture with report type detection
  async captureReportFromCamera(reportType: ReportType): Promise<File | null> {
    return new Promise((resolve) => {
      const input = document.createElement('input');
      input.type = 'file';
      input.accept = 'image/*,.pdf,.docx';
      input.capture = 'environment';

      input.onchange = (event) => {
        const target = event.target as HTMLInputElement;
        if (target.files && target.files[0]) {
          const file = target.files[0];
          // Add metadata to file for report type
          (file as any).reportType = reportType;
          resolve(file);
        } else {
          resolve(null);
        }
      };

      input.click();
    });
  }

  // Select report from gallery
  async selectReportFromGallery(reportType: ReportType): Promise<File | null> {
    return new Promise((resolve) => {
      const input = document.createElement('input');
      input.type = 'file';
      input.accept = 'image/*,.pdf,.docx';

      input.onchange = (event) => {
        const target = event.target as HTMLInputElement;
        if (target.files && target.files[0]) {
          const file = target.files[0];
          (file as any).reportType = reportType;
          resolve(file);
        } else {
          resolve(null);
        }
      };

      input.click();
    });
  }

  async captureImageFromCamera(): Promise<File | null> {
    return new Promise((resolve) => {
      const input = document.createElement('input');
      input.type = 'file';
      input.accept = 'image/*,.pdf,.docx';
      input.capture = 'environment';

      input.onchange = (event) => {
        const target = event.target as HTMLInputElement;
        if (target.files && target.files[0]) {
          resolve(target.files[0]);
        } else {
          resolve(null);
        }
      };

      input.click();
    });
  }

  async selectImageFromGallery(): Promise<File | null> {
    return new Promise((resolve) => {
      const input = document.createElement('input');
      input.type = 'file';
      input.accept = 'image/*,.pdf,.docx';

      input.onchange = (event) => {
        const target = event.target as HTMLInputElement;
        if (target.files && target.files[0]) {
          resolve(target.files[0]);
        } else {
          resolve(null);
        }
      };

      input.click();
    });
  }

  validateFile(file: File, maxSize: number = 10 * 1024 * 1024): { valid: boolean; error?: string } {
    // Check file size (default 10MB)
    if (file.size > maxSize) {
      return {
        valid: false,
        error: `File size must be less than ${Math.round(maxSize / 1024 / 1024)}MB`,
      };
    }

    // Check file type - now includes PDF and DOCX
    const allowedTypes = [
      'image/jpeg', 
      'image/jpg', 
      'image/png', 
      'image/gif', 
      'image/webp',
      'application/pdf',
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
    ];
    
    if (!allowedTypes.includes(file.type)) {
      return {
        valid: false,
        error: 'Only image files (JPEG, PNG, GIF, WebP), PDF, and DOCX files are allowed',
      };
    }

    return { valid: true };
  }

  async compressImage(file: File, maxWidth: number = 1920, quality: number = 0.8): Promise<File> {
    return new Promise((resolve) => {
      const canvas = document.createElement('canvas');
      const ctx = canvas.getContext('2d')!;
      const img = new Image();

      img.onload = () => {
        // Calculate new dimensions
        const ratio = Math.min(maxWidth / img.width, maxWidth / img.height);
        const newWidth = img.width * ratio;
        const newHeight = img.height * ratio;

        canvas.width = newWidth;
        canvas.height = newHeight;

        // Draw and compress
        ctx.drawImage(img, 0, 0, newWidth, newHeight);

        canvas.toBlob(
          (blob) => {
            if (blob) {
              const compressedFile = new File([blob], file.name, {
                type: file.type,
                lastModified: Date.now(),
              });
              resolve(compressedFile);
            } else {
              resolve(file);
            }
          },
          file.type,
          quality
        );
      };

      img.src = URL.createObjectURL(file);
    });
  }
} 