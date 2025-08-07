/**
 * Enhanced Multimodal AI Service
 * Handles multimodal fusion, explainability, clinical decision support, and edge AI
 */

export interface MultimodalFusionRequest {
  text_data?: string;
  image_data?: number[][]; // 2D array for image data
  structured_data?: Record<string, any>;
}

export interface MultimodalFusionResponse {
  prediction: string;
  confidence: number;
  modality_contributions: {
    text: number;
    image: number;
    structured: number;
  };
  details: string;
}

export interface ExplainMultimodalRequest {
  fused_result: MultimodalFusionResponse;
}

export interface ExplainMultimodalResponse {
  explanations: {
    text: string;
    image: string;
    structured: string;
  };
  uncertainty: number;
  global_explanation: string;
}

export interface ClinicalDecisionRequest {
  patient_data: Record<string, any>;
}

export interface ClinicalDecisionResponse {
  recommendations: string[];
  differential_diagnosis: string[];
  next_steps: string[];
}

export interface EdgeAIRequest {
  input_data: Record<string, any>;
}

export interface EdgeAIResponse {
  prediction: string;
  confidence: number;
  mode: string;
}

export class EnhancedMultimodalService {
  private baseUrl: string;

  constructor(baseUrl: string = 'http://localhost:8000') {
    this.baseUrl = baseUrl;
  }

  /**
   * Fuse multiple modalities (text, image, structured data) for medical analysis
   */
  async fuseModalities(request: MultimodalFusionRequest): Promise<MultimodalFusionResponse> {
    try {
      const response = await fetch(`${this.baseUrl}/api/enhanced-multimodal/fuse-modalities`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(request),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('Error fusing modalities:', error);
      throw error;
    }
  }

  /**
   * Get explanations for multimodal predictions
   */
  async explainMultimodal(request: ExplainMultimodalRequest): Promise<ExplainMultimodalResponse> {
    try {
      const response = await fetch(`${this.baseUrl}/api/enhanced-multimodal/explain-multimodal`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(request),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('Error explaining multimodal result:', error);
      throw error;
    }
  }

  /**
   * Get clinical decision support recommendations
   */
  async getClinicalDecisionSupport(request: ClinicalDecisionRequest): Promise<ClinicalDecisionResponse> {
    try {
      const response = await fetch(`${this.baseUrl}/api/enhanced-multimodal/clinical-decision-support`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(request),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('Error getting clinical decision support:', error);
      throw error;
    }
  }

  /**
   * Perform edge AI inference for lightweight analysis
   */
  async edgeInfer(request: EdgeAIRequest): Promise<EdgeAIResponse> {
    try {
      const response = await fetch(`${this.baseUrl}/api/enhanced-multimodal/edge-infer`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(request),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('Error performing edge inference:', error);
      throw error;
    }
  }

  /**
   * Convert image file to array format for API
   */
  async imageToArray(file: File): Promise<number[][]> {
    return new Promise((resolve, reject) => {
      const canvas = document.createElement('canvas');
      const ctx = canvas.getContext('2d');
      const img = new Image();

      img.onload = () => {
        // Resize to standard size (e.g., 224x224)
        canvas.width = 224;
        canvas.height = 224;
        ctx?.drawImage(img, 0, 0, 224, 224);

        const imageData = ctx?.getImageData(0, 0, 224, 224);
        if (!imageData) {
          reject(new Error('Failed to get image data'));
          return;
        }

        // Convert to grayscale array
        const array: number[][] = [];
        for (let y = 0; y < 224; y++) {
          const row: number[] = [];
          for (let x = 0; x < 224; x++) {
            const index = (y * 224 + x) * 4;
            const r = imageData.data[index];
            const g = imageData.data[index + 1];
            const b = imageData.data[index + 2];
            // Convert to grayscale
            const gray = (r + g + b) / 3;
            row.push(gray);
          }
          array.push(row);
        }

        resolve(array);
      };

      img.onerror = () => reject(new Error('Failed to load image'));
      img.src = URL.createObjectURL(file);
    });
  }
} 