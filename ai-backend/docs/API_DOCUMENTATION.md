# 🏥 Medoli AI - Comprehensive API Documentation

## 📋 Overview

Medoli AI provides a comprehensive suite of APIs for medical AI analysis, including multi-provider AI integration, medical imaging, voice analysis, predictive analytics, blockchain medical records, and real-time communication.

### Base URL
```
Production: https://api.medoli.ai
Development: http://localhost:8000
```

### Authentication
All API endpoints require authentication using Bearer tokens:
```
Authorization: Bearer <your-jwt-token>
```

---

## 🤖 Multi-Provider AI (MCP) Endpoints

### Medical Query Analysis
Analyze medical queries using ensemble AI providers.

```http
POST /api/mcp/medical/query
```

**Request Body:**
```json
{
  "query": "Patient has chest pain and shortness of breath",
  "ensembleMode": true,
  "preferredProviders": ["medgemma", "openai", "anthropic"],
  "strategy": "consensus",
  "context": {
    "patient_age": 45,
    "medical_history": ["hypertension"],
    "current_medications": ["lisinopril"]
  }
}
```

**Response:**
```json
{
  "analysis_id": "uuid-string",
  "finalResponse": {
    "analysis": "Detailed medical analysis...",
    "risk_assessment": "moderate",
    "recommendations": ["ECG", "Chest X-ray", "Cardiac enzymes"],
    "urgency": "urgent"
  },
  "confidence": 0.92,
  "providersUsed": ["medgemma", "openai", "anthropic"],
  "strategy": "consensus",
  "consensusLevel": 0.85,
  "timestamp": "2024-01-01T12:00:00Z"
}
```

### Image Analysis
Analyze medical images using multiple AI providers.

```http
POST /api/mcp/image/analyze
```

**Request Body:**
```json
{
  "image": "base64-encoded-image-data",
  "modality": "xray",
  "analysisType": "comprehensive",
  "ensembleMode": true,
  "enhancedAnalysis": true
}
```

**Response:**
```json
{
  "analysis_id": "uuid-string",
  "modality": "xray",
  "findings": [
    {
      "finding": "pulmonary_nodule",
      "confidence": 0.87,
      "location": "right_upper_lobe",
      "size_mm": 8.5,
      "characteristics": ["well-defined", "round"]
    }
  ],
  "risk_assessment": "intermediate",
  "recommendations": ["Follow-up CT in 3 months", "Consider biopsy"],
  "confidence": 0.89,
  "providersUsed": ["medgemma", "google", "openai"]
}
```

### Voice Analysis
Process and analyze voice input for medical content.

```http
POST /api/mcp/voice/analyze
```

**Request Body:**
```json
{
  "audio": "base64-encoded-audio-data",
  "format": "webm",
  "language": "en-US",
  "medicalContext": true,
  "realTime": false
}
```

**Response:**
```json
{
  "transcription": "I have been experiencing chest pain...",
  "confidence": 0.95,
  "medicalEntities": [
    {
      "type": "SYMPTOM",
      "value": "chest pain",
      "confidence": 0.93,
      "startTime": 2.1,
      "endTime": 3.4
    }
  ],
  "healthIndicators": [
    {
      "type": "CARDIAC",
      "severity": "moderate",
      "possibleCauses": ["angina", "myocardial_infarction"],
      "recommendations": ["Seek immediate medical attention"]
    }
  ],
  "sentiment": {
    "sentiment": "concerned",
    "score": 0.7
  },
  "urgencyLevel": "urgent"
}
```

---

## 🏥 Medical Imaging Endpoints

### Upload Medical Image
Upload and queue medical images for analysis.

```http
POST /api/medical-imaging/upload
```

**Request (Multipart Form):**
```
file: [image file]
modality: "xray"
patient_id: "patient-uuid"
study_description: "Chest X-ray for chest pain"
urgency: "urgent"
```

**Response:**
```json
{
  "analysis_id": "uuid-string",
  "status": "processing",
  "message": "Image uploaded successfully. Analysis in progress.",
  "estimated_completion": "2-5 minutes",
  "modality": "xray",
  "urgency": "urgent"
}
```

### Comprehensive Image Analysis
Perform detailed analysis of medical images.

```http
POST /api/medical-imaging/analyze
```

**Request Body:**
```json
{
  "image_data": "base64-encoded-image",
  "modality": "ct",
  "analysis_type": "comprehensive",
  "clinical_context": "Follow-up scan for lung nodule",
  "ai_providers": ["medgemma", "google"],
  "ensemble_mode": true
}
```

**Response:**
```json
{
  "analysis_id": "uuid-string",
  "modality": "ct",
  "results": {
    "computer_vision": {
      "segmentation": {
        "anatomical_structures": ["lungs", "heart", "bones"],
        "pathology_segmentation": ["nodule"]
      },
      "measurements": {
        "nodule_volume_ml": 0.8,
        "nodule_diameter_mm": 12.3
      }
    },
    "medical_analysis": {
      "findings": ["Stable pulmonary nodule"],
      "comparison": "No significant change from prior",
      "recommendations": ["Continue surveillance"]
    }
  },
  "confidence": 0.91,
  "urgency_assessment": "routine"
}
```

### Batch Image Analysis
Process multiple images for screening studies.

```http
POST /api/medical-imaging/batch-analyze
```

**Request (Multipart Form):**
```
files: [array of image files]
modality: "mammography"
analysis_type: "screening"
```

**Response:**
```json
{
  "batch_id": "uuid-string",
  "analysis_ids": ["uuid1", "uuid2", "uuid3"],
  "total_images": 50,
  "status": "processing",
  "estimated_completion": "100 minutes"
}
```

---

## 🔮 Predictive Analytics Endpoints

### Disease Risk Prediction
Predict disease risk based on patient data.

```http
POST /api/predictive/disease-risk
```

**Request Body:**
```json
{
  "patient_data": {
    "age": 45,
    "gender": "male",
    "vitals": {
      "blood_pressure": [130, 85],
      "heart_rate": 78,
      "bmi": 28.5
    },
    "lab_results": {
      "cholesterol": 240,
      "glucose": 110,
      "hba1c": 6.1
    },
    "lifestyle": {
      "smoking": false,
      "exercise_frequency": 2,
      "alcohol_consumption": "moderate"
    },
    "family_history": ["diabetes", "heart_disease"]
  },
  "prediction_types": ["cardiovascular", "diabetes", "cancer"],
  "timeframe": "5_years",
  "ensemble_mode": true
}
```

**Response:**
```json
{
  "prediction_id": "uuid-string",
  "risk_scores": {
    "cardiovascular": {
      "risk_percentage": 23.5,
      "risk_level": "moderate",
      "key_factors": ["blood_pressure", "cholesterol", "family_history"]
    },
    "diabetes": {
      "risk_percentage": 18.2,
      "risk_level": "low_moderate",
      "key_factors": ["bmi", "glucose", "family_history"]
    }
  },
  "recommendations": [
    {
      "type": "lifestyle",
      "priority": "high",
      "description": "Increase physical activity to 150 min/week",
      "impact_reduction": 15.2
    }
  ],
  "confidence": 0.87,
  "timeframe": "5_years"
}
```

### Treatment Outcome Prediction
Predict treatment success and recovery time.

```http
POST /api/predictive/treatment-outcome
```

**Request Body:**
```json
{
  "patient_data": {
    "condition": "pneumonia",
    "severity": "moderate",
    "comorbidities": ["diabetes"],
    "current_medications": ["antibiotics", "bronchodilator"]
  },
  "treatment_plan": {
    "medications": ["amoxicillin", "albuterol"],
    "duration_days": 7,
    "follow_up_schedule": ["day_3", "day_7", "day_14"]
  }
}
```

**Response:**
```json
{
  "prediction_id": "uuid-string",
  "success_probability": 0.92,
  "recovery_time_days": 8,
  "complications_risk": 0.15,
  "factors_affecting_outcome": [
    {
      "factor": "diabetes",
      "impact": "negative",
      "severity": "moderate"
    }
  ],
  "monitoring_recommendations": [
    "Monitor blood glucose closely",
    "Watch for signs of respiratory distress"
  ]
}
```

---

## 🔗 Blockchain Medical Records Endpoints

### Store Medical Record
Store encrypted medical records on blockchain.

```http
POST /api/blockchain/store-record
```

**Request Body:**
```json
{
  "patient_id": "patient-uuid",
  "provider_id": "provider-uuid",
  "record_type": "diagnosis",
  "data": {
    "diagnosis": "Type 2 Diabetes Mellitus",
    "icd_10_code": "E11.9",
    "date_diagnosed": "2024-01-15",
    "severity": "mild",
    "treatment_plan": "Metformin 500mg BID"
  },
  "encrypt": true
}
```

**Response:**
```json
{
  "record_id": "uuid-string",
  "status": "pending",
  "hash": "sha256-hash",
  "encrypted": true,
  "message": "Record stored successfully"
}
```

### Retrieve Medical Record
Retrieve and decrypt medical records.

```http
GET /api/blockchain/record/{record_id}
```

**Query Parameters:**
- `decrypt`: boolean (default: true)

**Response:**
```json
{
  "record": {
    "record_id": "uuid-string",
    "patient_id": "patient-uuid",
    "provider_id": "provider-uuid",
    "record_type": "diagnosis",
    "data": {
      "diagnosis": "Type 2 Diabetes Mellitus",
      "icd_10_code": "E11.9"
    },
    "timestamp": "2024-01-15T10:30:00Z",
    "hash": "sha256-hash"
  },
  "access_granted": true,
  "decrypted": true
}
```

### Manage Consent
Manage patient consent for data access.

```http
POST /api/blockchain/consent
```

**Request Body:**
```json
{
  "patient_id": "patient-uuid",
  "provider_id": "provider-uuid",
  "consent_type": "data_sharing",
  "granted": true,
  "scope": ["diagnosis", "treatment_history", "lab_results"],
  "expiry_days": 365,
  "conditions": {
    "purpose": "treatment",
    "data_minimization": true
  }
}
```

**Response:**
```json
{
  "consent_id": "uuid-string",
  "status": "recorded",
  "expiry_date": "2025-01-15T10:30:00Z",
  "message": "Consent granted successfully"
}
```

### Emergency Access
Provide emergency access to critical medical information.

```http
POST /api/blockchain/emergency-access
```

**Request Body:**
```json
{
  "patient_id": "patient-uuid",
  "emergency_provider_id": "provider-uuid",
  "emergency_type": "cardiac_arrest",
  "justification": "Patient unconscious, requires immediate medical history"
}
```

**Response:**
```json
{
  "access_granted": true,
  "access_type": "emergency",
  "records": [
    {
      "record_type": "allergies",
      "data": {"allergies": ["penicillin"]}
    },
    {
      "record_type": "medications",
      "data": {"current_medications": ["warfarin", "metoprolol"]}
    }
  ],
  "expiry": "2024-01-16T10:30:00Z",
  "justification": "Emergency access granted"
}
```

---

## 🧠 Advanced NLP Endpoints

### Medical Text Analysis
Analyze medical text for entities, sentiment, and insights.

```http
POST /api/nlp/analyze
```

**Request Body:**
```json
{
  "text": "Patient presents with acute chest pain radiating to left arm. History of hypertension and diabetes. Current medications include metformin and lisinopril.",
  "analysis_types": ["entities", "sentiment", "summary", "classification"],
  "medical_context": true,
  "language": "en"
}
```

**Response:**
```json
{
  "entities": [
    {
      "text": "chest pain",
      "type": "SYMPTOM",
      "confidence": 0.95,
      "start": 20,
      "end": 30
    },
    {
      "text": "hypertension",
      "type": "CONDITION",
      "confidence": 0.92,
      "start": 75,
      "end": 87
    },
    {
      "text": "metformin",
      "type": "MEDICATION",
      "confidence": 0.98,
      "start": 140,
      "end": 149
    }
  ],
  "sentiment": {
    "sentiment": "concerned",
    "score": 0.72,
    "confidence": 0.88
  },
  "summary": "Patient with acute chest pain, history of chronic conditions, on appropriate medications.",
  "classification": {
    "urgency": "high",
    "specialty": "cardiology",
    "confidence": 0.91
  },
  "key_phrases": [
    "acute chest pain",
    "radiating to left arm",
    "history of hypertension"
  ]
}
```

### Clinical Note Processing
Process and structure clinical notes.

```http
POST /api/nlp/clinical-notes
```

**Request Body:**
```json
{
  "clinical_note": "Chief Complaint: Chest pain. HPI: 45 yo male with 2 hour history of substernal chest pain...",
  "structure_output": true,
  "extract_billing_codes": true
}
```

**Response:**
```json
{
  "structured_note": {
    "chief_complaint": "Chest pain",
    "history_present_illness": "45 yo male with 2 hour history of substernal chest pain...",
    "assessment_plan": "Acute coronary syndrome, rule out MI",
    "medications": ["aspirin", "metoprolol"],
    "allergies": ["NKDA"]
  },
  "billing_codes": {
    "icd_10": ["I25.9", "R06.02"],
    "cpt_codes": ["99213", "93000"]
  },
  "quality_score": 0.89
}
```

---

## 🌐 IoT and Wearables Integration

### Device Data Processing
Process data from IoT devices and wearables.

```http
POST /api/iot/process-data
```

**Request Body:**
```json
{
  "device_type": "smartwatch",
  "device_id": "device-uuid",
  "patient_id": "patient-uuid",
  "data": {
    "heart_rate": [72, 75, 68, 80, 73],
    "steps": 8500,
    "sleep_hours": 7.5,
    "activity_level": "moderate",
    "timestamp": "2024-01-15T10:30:00Z"
  },
  "analysis_requested": true
}
```

**Response:**
```json
{
  "analysis_id": "uuid-string",
  "processed_data": {
    "heart_rate_analysis": {
      "average": 73.6,
      "variability": "normal",
      "anomalies": []
    },
    "activity_analysis": {
      "daily_goal_met": true,
      "activity_trend": "improving"
    }
  },
  "health_insights": [
    "Heart rate within normal range",
    "Good activity level maintained"
  ],
  "recommendations": [
    "Continue current activity level",
    "Monitor heart rate during exercise"
  ],
  "alerts": []
}
```

---

## 🔄 WebSocket Endpoints

### Real-time Communication
Connect to WebSocket for real-time updates.

```
ws://localhost:8000/ws
```

**Connection Parameters:**
```javascript
const ws = new WebSocket('ws://localhost:8000/ws?token=your-jwt-token');
```

**Message Types:**

#### Send Medical Query
```json
{
  "type": "medical_query",
  "data": {
    "query": "Patient has fever and cough",
    "context": {"patient_age": 30}
  },
  "timestamp": "2024-01-15T10:30:00Z"
}
```

#### Send Voice Data
```json
{
  "type": "voice_data",
  "data": {
    "audio": "base64-encoded-audio",
    "format": "webm"
  },
  "timestamp": "2024-01-15T10:30:00Z"
}
```

#### Receive Responses
```json
{
  "type": "medical_response",
  "payload": {
    "analysis": "Based on symptoms, possible viral infection...",
    "recommendations": ["Rest", "Hydration", "Monitor temperature"]
  }
}
```

---

## 📊 Error Handling

### Standard Error Response
```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid input parameters",
    "details": {
      "field": "patient_id",
      "reason": "Required field missing"
    },
    "timestamp": "2024-01-15T10:30:00Z",
    "request_id": "req-uuid"
  }
}
```

### Error Codes
- `AUTHENTICATION_ERROR` (401): Invalid or missing authentication
- `AUTHORIZATION_ERROR` (403): Insufficient permissions
- `VALIDATION_ERROR` (400): Invalid input parameters
- `NOT_FOUND` (404): Resource not found
- `RATE_LIMIT_EXCEEDED` (429): Too many requests
- `INTERNAL_ERROR` (500): Server error
- `SERVICE_UNAVAILABLE` (503): Service temporarily unavailable

---

## 🔐 Security

### Rate Limiting
- **Standard endpoints**: 100 requests per minute
- **AI analysis endpoints**: 20 requests per minute
- **File upload endpoints**: 10 requests per minute

### Data Encryption
- All sensitive data encrypted at rest using AES-256
- Data in transit protected with TLS 1.3
- Medical records use additional patient-specific encryption

### Audit Logging
All API calls are logged with:
- Request timestamp
- User ID and IP address
- Endpoint accessed
- Response status
- Data accessed (for medical records)

---

## 📈 Monitoring and Analytics

### Health Check
```http
GET /api/health
```

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00Z",
  "services": {
    "database": "healthy",
    "ai_providers": {
      "medgemma": "healthy",
      "openai": "healthy",
      "anthropic": "healthy"
    },
    "blockchain": "healthy"
  },
  "version": "1.0.0"
}
```

### API Metrics
```http
GET /api/metrics
```

**Response:**
```json
{
  "requests_per_minute": 45,
  "average_response_time_ms": 250,
  "error_rate_percent": 0.5,
  "ai_provider_status": {
    "medgemma": {"uptime": 99.9, "avg_response_ms": 1200},
    "openai": {"uptime": 99.8, "avg_response_ms": 800}
  }
}
```

---

## 🚀 SDK and Libraries

### Python SDK
```python
from medoli_ai import MedoliClient

client = MedoliClient(api_key="your-api-key")

# Medical query
result = client.medical_query(
    "Patient has chest pain",
    ensemble_mode=True
)

# Image analysis
analysis = client.analyze_image(
    image_path="chest_xray.jpg",
    modality="xray"
)
```

### JavaScript SDK
```javascript
import { MedoliClient } from '@medoli/ai-sdk';

const client = new MedoliClient({
  apiKey: 'your-api-key',
  baseUrl: 'https://api.medoli.ai'
});

// Medical query
const result = await client.medicalQuery({
  query: "Patient has chest pain",
  ensembleMode: true
});
```

---

## 📞 Support

- **Documentation**: https://docs.medoli.ai
- **API Status**: https://status.medoli.ai
- **Support Email**: api-support@medoli.ai
- **Developer Forum**: https://forum.medoli.ai

---

*Last updated: January 15, 2024*
*API Version: 1.0.0* 