/**
 * Enhanced Multimodal AI Service Tests
 */

import { EnhancedMultimodalService } from '../services/enhancedMultimodalService';

describe('EnhancedMultimodalService', () => {
  let service: EnhancedMultimodalService;

  beforeEach(() => {
    service = new EnhancedMultimodalService('http://localhost:8000');
  });

  describe('fuseModalities', () => {
    it('should handle text-only fusion', async () => {
      const request = {
        text_data: 'Patient reports chest pain and shortness of breath',
      };

      // Mock the fetch call
      global.fetch = jest.fn().mockResolvedValue({
        ok: true,
        json: async () => ({
          prediction: 'Cardiovascular concern',
          confidence: 0.85,
          modality_contributions: {
            text: 1.0,
            image: 0.0,
            structured: 0.0,
          },
          details: 'Text analysis indicates potential cardiovascular issues',
        }),
      });

      const result = await service.fuseModalities(request);

      expect(result.prediction).toBe('Cardiovascular concern');
      expect(result.confidence).toBe(0.85);
      expect(result.modality_contributions.text).toBe(1.0);
    });

    it('should handle multimodal fusion', async () => {
      const request = {
        text_data: 'Patient reports chest pain',
        image_data: [[1, 2, 3], [4, 5, 6]], // Mock image data
        structured_data: { age: 45, heartRate: 120 },
      };

      global.fetch = jest.fn().mockResolvedValue({
        ok: true,
        json: async () => ({
          prediction: 'High risk cardiovascular event',
          confidence: 0.92,
          modality_contributions: {
            text: 0.4,
            image: 0.3,
            structured: 0.3,
          },
          details: 'Combined analysis shows high risk',
        }),
      });

      const result = await service.fuseModalities(request);

      expect(result.prediction).toBe('High risk cardiovascular event');
      expect(result.confidence).toBe(0.92);
      expect(result.modality_contributions.text).toBe(0.4);
    });
  });

  describe('explainMultimodal', () => {
    it('should generate explanations', async () => {
      const fusedResult = {
        prediction: 'Cardiovascular concern',
        confidence: 0.85,
        modality_contributions: {
          text: 1.0,
          image: 0.0,
          structured: 0.0,
        },
        details: 'Text analysis indicates potential cardiovascular issues',
      };

      global.fetch = jest.fn().mockResolvedValue({
        ok: true,
        json: async () => ({
          explanations: {
            text: 'Text analysis identified cardiovascular keywords',
            image: 'No image data provided',
            structured: 'No structured data provided',
          },
          uncertainty: 0.15,
          global_explanation: 'Overall assessment based on text analysis',
        }),
      });

      const result = await service.explainMultimodal({ fused_result: fusedResult });

      expect(result.explanations.text).toBe('Text analysis identified cardiovascular keywords');
      expect(result.uncertainty).toBe(0.15);
    });
  });

  describe('getClinicalDecisionSupport', () => {
    it('should provide clinical recommendations', async () => {
      const patientData = {
        age: 45,
        symptoms: 'Chest pain, shortness of breath',
        vitalSigns: { heartRate: 120, bloodPressure: '140/90' },
      };

      global.fetch = jest.fn().mockResolvedValue({
        ok: true,
        json: async () => ({
          recommendations: ['Immediate ECG', 'Cardiac consultation'],
          differential_diagnosis: ['Angina', 'Myocardial infarction'],
          next_steps: ['Emergency evaluation', 'Cardiac markers'],
        }),
      });

      const result = await service.getClinicalDecisionSupport({ patient_data: patientData });

      expect(result.recommendations).toContain('Immediate ECG');
      expect(result.differential_diagnosis).toContain('Angina');
      expect(result.next_steps).toContain('Emergency evaluation');
    });
  });

  describe('edgeInfer', () => {
    it('should perform edge AI inference', async () => {
      const inputData = {
        symptoms: 'Mild headache',
        vitalSigns: { temperature: 98.6, heartRate: 72 },
      };

      global.fetch = jest.fn().mockResolvedValue({
        ok: true,
        json: async () => ({
          prediction: 'Low risk',
          confidence: 0.78,
          mode: 'edge',
        }),
      });

      const result = await service.edgeInfer({ input_data: inputData });

      expect(result.prediction).toBe('Low risk');
      expect(result.confidence).toBe(0.78);
      expect(result.mode).toBe('edge');
    });
  });
}); 