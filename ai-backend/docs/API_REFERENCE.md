# Medoli AI - Complete API Reference

## Base URL
```
https://api.medoli.ai/v1
```

## Authentication

All API requests require authentication using JWT tokens.

### Get Access Token
```http
POST /auth/login
Content-Type: application/json

{
  "username": "your_username",
  "password": "your_password"
}
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 3600,
  "refresh_token": "refresh_token_here"
}
```

### Use Token in Requests
```http
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

## MCP (Model Context Protocol) Endpoints

### Text Generation
```http
POST /mcp/generate
Content-Type: application/json

{
  "prompt": "Explain diabetes symptoms",
  "model": "openai",
  "temperature": 0.7,
  "max_tokens": 1000,
  "use_ensemble": true
}
```

**Response:**
```json
{
  "text": "Diabetes symptoms include frequent urination, excessive thirst...",
  "model_used": "openai",
  "ensemble_mode": true,
  "confidence": 0.92,
  "tokens_used": 150,
  "processing_time_ms": 1250
}
```

### Medical Query
```http
POST /mcp/medical/query
Content-Type: application/json

{
  "query": "What are the symptoms of diabetes?",
  "patient_context": {
    "age": 45,
    "gender": "male",
    "existing_conditions": ["hypertension"]
  }
}
```

**Response:**
```json
{
  "answer": "Based on your age and medical history...",
  "medical_entities": [
    {
      "type": "symptom",
      "value": "frequent urination",
      "confidence": 0.95
    }
  ],
  "compliance_check": "passed",
  "recommendations": [
    "Schedule blood glucose test",
    "Monitor symptoms daily"
  ]
}
```

### List Tools
```http
GET /mcp/tools
```

**Response:**
```json
{
  "tools": [
    {
      "name": "text_generation",
      "description": "Generate text using AI providers",
      "input_schema": {
        "type": "object",
        "properties": {
          "prompt": {"type": "string"},
          "model": {"type": "string"}
        }
      }
    }
  ]
}
```

### Health Check
```http
GET /mcp/health
```

**Response:**
```json
{
  "status": "healthy",
  "mcp_server": "connected",
  "available_tools": 4,
  "providers": ["openai", "anthropic", "google"],
  "uptime_seconds": 86400
}
```

## Medical Imaging Endpoints

### Analyze Medical Image
```http
POST /imaging/analyze
Content-Type: multipart/form-data

{
  "image": [binary_file],
  "modality": "xray",
  "analysis_type": "comprehensive",
  "patient_context": {
    "age": 45,
    "gender": "male"
  }
}
```

**Response:**
```json
{
  "analysis_id": "img_123456",
  "modality": "xray",
  "pathologies": [
    {
      "type": "pneumonia",
      "confidence": 0.85,
      "location": "right_lower_lobe",
      "severity": "moderate"
    }
  ],
  "anatomical_structures": [
    {
      "structure": "lungs",
      "confidence": 0.94,
      "volume_ml": 2500
    }
  ],
  "measurements": {
    "cardiac_thoracic_ratio": 0.52,
    "lung_volume": "2500ml"
  },
  "quality_assessment": {
    "overall_quality": "excellent",
    "resolution": "high",
    "artifacts": "none"
  },
  "recommendations": [
    "Consider follow-up imaging in 2 weeks",
    "Prescribe appropriate antibiotics"
  ]
}
```

### Detect Pathologies
```http
POST /imaging/detect-pathology
Content-Type: multipart/form-data

{
  "image": [binary_file],
  "modality": "mri",
  "pathology_types": ["tumor", "lesion", "atrophy"]
}
```

### Segment Anatomy
```http
POST /imaging/segment
Content-Type: multipart/form-data

{
  "image": [binary_file],
  "modality": "ct",
  "structures": ["lungs", "heart", "vessels"]
}
```

### Measure Structures
```http
POST /imaging/measure
Content-Type: multipart/form-data

{
  "image": [binary_file],
  "modality": "xray",
  "measurements": ["cardiac_thoracic_ratio", "lung_volume"]
}
```

## Voice AI Endpoints

### Transcribe Audio
```http
POST /voice/transcribe
Content-Type: multipart/form-data

{
  "audio": [binary_file],
  "language": "en",
  "medical_context": true,
  "speaker_identification": true
}
```

**Response:**
```json
{
  "transcription": "Patient reports chest pain and shortness of breath...",
  "confidence": 0.92,
  "language": "en",
  "medical_entities": [
    {
      "type": "symptom",
      "value": "chest pain",
      "confidence": 0.95
    }
  ],
  "speech_analysis": {
    "speaking_rate": 145,
    "pitch_variation": 0.15,
    "health_indicators": [
      {
        "type": "rapid_speech",
        "severity": "mild",
        "possible_causes": ["anxiety", "pain"]
      }
    ]
  },
  "segments": [
    {
      "start": 0.0,
      "end": 2.5,
      "text": "Patient reports chest pain",
      "speaker": "patient"
    }
  ]
}
```

### Generate Speech
```http
POST /voice/generate
Content-Type: application/json

{
  "text": "Your blood pressure is normal at 120/80",
  "language": "en",
  "voice_profile": "general",
  "medical_context": true
}
```

**Response:**
```json
{
  "audio_url": "https://api.medoli.ai/audio/generated_123456.wav",
  "duration_seconds": 3.2,
  "voice_profile": "general",
  "pronunciation_hints": [
    {
      "term": "blood pressure",
      "pronunciation": "bluhd PREH-shur"
    }
  ]
}
```

### Real-time Consultation
```http
POST /voice/consultation
Content-Type: application/json

{
  "specialty": "cardiology",
  "language": "en",
  "patient_context": {
    "age": 45,
    "chief_complaint": "chest pain"
  }
}
```

**Response:**
```json
{
  "session_id": "consult_123456",
  "websocket_url": "wss://api.medoli.ai/voice/ws/consult_123456",
  "specialty": "cardiology",
  "language": "en",
  "features": ["transcription", "speech_generation", "medical_analysis"]
}
```

### Multilingual Support
```http
POST /voice/multilingual
Content-Type: multipart/form-data

{
  "audio": [binary_file],
  "source_language": "es",
  "target_language": "en",
  "medical_context": true
}
```

## Predictive Analytics Endpoints

### Disease Risk Prediction
```http
POST /analytics/disease-risk
Content-Type: application/json

{
  "patient_data": {
    "age": 45,
    "gender": "male",
    "bmi": 28.5,
    "family_history": ["diabetes"],
    "vital_signs": {
      "systolic_bp": 140,
      "diastolic_bp": 90,
      "heart_rate": 75
    },
    "lab_results": {
      "fasting_glucose": 110,
      "hba1c": 5.8,
      "ldl_cholesterol": 120
    },
    "lifestyle": {
      "smoking": false,
      "physical_activity_hours_per_week": 2,
      "sleep_hours_per_night": 6
    }
  },
  "disease_type": "diabetes",
  "time_horizon": 5
}
```

**Response:**
```json
{
  "disease_type": "diabetes",
  "risk_score": 0.75,
  "risk_level": "high",
  "time_horizon_years": 5,
  "risk_breakdown": {
    "modifiable_risks": [
      {
        "factor": "obesity",
        "impact": "high",
        "modifiable": true
      }
    ],
    "non_modifiable_risks": [
      {
        "factor": "age",
        "impact": "medium",
        "modifiable": false
      }
    ]
  },
  "recommendations": [
    {
      "type": "lifestyle",
      "priority": "high",
      "recommendation": "Implement lifestyle modifications",
      "expected_impact": "20-30% risk reduction"
    }
  ],
  "confidence": 0.88
}
```

### Treatment Outcome Prediction
```http
POST /analytics/treatment-outcome
Content-Type: application/json

{
  "patient_data": {
    "age": 45,
    "gender": "male",
    "comorbidities": ["hypertension"],
    "treatment_history": {
      "previous_treatments_count": 2,
      "treatment_failures": 1,
      "adherence_rate": 0.8
    }
  },
  "treatment_plan": {
    "medications": ["metformin", "lisinopril"],
    "duration_weeks": 12,
    "dosage_strength": 1.0,
    "combination_therapy": true
  },
  "outcome_type": "response"
}
```

**Response:**
```json
{
  "treatment_plan": {
    "medications": ["metformin", "lisinopril"],
    "duration_weeks": 12
  },
  "outcome_probability": 0.78,
  "expected_timeline": {
    "expected_response_weeks": 4,
    "full_effect_weeks": 12,
    "maintenance_duration_months": 6
  },
  "risk_factors": [
    {
      "risk": "medication_interaction",
      "severity": "moderate",
      "description": "Potential interaction with current medications"
    }
  ],
  "recommendations": [
    {
      "type": "monitoring",
      "recommendation": "Monitor treatment response weekly",
      "priority": "high"
    }
  ]
}
```

### Patient Deterioration Prediction
```http
POST /analytics/deterioration
Content-Type: application/json

{
  "patient_data": {
    "age": 65,
    "comorbidities": ["diabetes", "hypertension"],
    "severity_score": 3
  },
  "vital_signs": [
    {
      "timestamp": "2024-01-15T10:00:00Z",
      "heart_rate": 85,
      "blood_pressure": "140/90",
      "temperature": 37.2,
      "oxygen_saturation": 95,
      "respiratory_rate": 18
    },
    {
      "timestamp": "2024-01-15T12:00:00Z",
      "heart_rate": 92,
      "blood_pressure": "145/95",
      "temperature": 37.5,
      "oxygen_saturation": 93,
      "respiratory_rate": 20
    }
  ],
  "time_window_hours": 24
}
```

**Response:**
```json
{
  "deterioration_probability": 0.65,
  "time_to_deterioration_hours": 36,
  "vital_trends": {
    "heart_rate_trend": 0.1,
    "blood_pressure_trend": -0.05,
    "temperature_trend": 0.02,
    "oxygen_saturation_trend": -0.01,
    "respiratory_rate_trend": 0.08
  },
  "alerts": [
    {
      "type": "warning",
      "message": "Increasing heart rate trend detected",
      "action_required": false
    }
  ],
  "risk_factors": [
    {
      "risk": "respiratory_distress",
      "probability": 0.3,
      "timeframe_hours": 12
    }
  ],
  "recommendations": [
    {
      "type": "monitoring",
      "recommendation": "Increase vital sign monitoring frequency",
      "priority": "high"
    }
  ]
}
```

### Medication Dosage Optimization
```http
POST /analytics/medication-optimization
Content-Type: application/json

{
  "patient_data": {
    "age": 45,
    "weight": 75,
    "creatinine_clearance": 85,
    "current_medications": ["warfarin", "aspirin"]
  },
  "medication": "metformin",
  "current_dosage": 500,
  "target_outcome": "glucose_control"
}
```

**Response:**
```json
{
  "medication": "metformin",
  "current_dosage": 500,
  "optimal_dosage": 750,
  "dosage_adjustment": 250,
  "target_outcome": "glucose_control",
  "drug_interactions": [
    {
      "interaction": "moderate",
      "medication": "warfarin",
      "effect": "Increased bleeding risk",
      "recommendation": "Monitor INR closely"
    }
  ],
  "monitoring_plan": {
    "frequency": "Weekly",
    "parameters": ["efficacy", "side_effects", "drug_levels"],
    "duration": "Until stable response"
  }
}
```

## Blockchain Medical Records Endpoints

### Add Medical Record
```http
POST /blockchain/record
Content-Type: application/json

{
  "patient_id": "P001",
  "record_type": "lab_result",
  "data": {
    "glucose": 120,
    "hba1c": 6.2,
    "ldl_cholesterol": 110
  },
  "provider_id": "DR001",
  "consent_level": "standard"
}
```

**Response:**
```json
{
  "record_id": "rec_123456789",
  "status": "pending",
  "timestamp": "2024-01-15T10:30:00Z",
  "block_index": 15,
  "record_hash": "abc123def456...",
  "consent_verified": true
}
```

### Retrieve Medical Records
```http
GET /blockchain/records?patient_id=P001&provider_id=DR001&record_types=lab_result,diagnosis&start_date=2024-01-01&end_date=2024-01-31
```

**Response:**
```json
{
  "patient_id": "P001",
  "records": [
    {
      "record_id": "rec_123456789",
      "record_type": "lab_result",
      "data": {
        "glucose": 120,
        "hba1c": 6.2
      },
      "timestamp": "2024-01-15T10:30:00Z",
      "provider_id": "DR001",
      "consent_level": "standard",
      "block_index": 15
    }
  ],
  "total_records": 5,
  "retrieved_at": "2024-01-15T11:00:00Z"
}
```

### Grant Consent
```http
POST /blockchain/consent
Content-Type: application/json

{
  "patient_id": "P001",
  "provider_id": "DR001",
  "consent_type": "standard",
  "scope": ["lab_result", "diagnosis", "medication"],
  "duration_days": 365
}
```

**Response:**
```json
{
  "consent_id": "cons_123456789",
  "status": "granted",
  "scope": ["lab_result", "diagnosis", "medication"],
  "expiry_date": "2025-01-15T10:30:00Z",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

### Revoke Consent
```http
DELETE /blockchain/consent
Content-Type: application/json

{
  "patient_id": "P001",
  "provider_id": "DR001",
  "consent_type": "standard"
}
```

### Verify Record Integrity
```http
GET /blockchain/verify?record_hash=abc123def456...
```

**Response:**
```json
{
  "record_hash": "abc123def456...",
  "block_index": 15,
  "hash_valid": true,
  "signature_valid": true,
  "chain_valid": true,
  "overall_integrity": true,
  "verified_at": "2024-01-15T11:00:00Z"
}
```

### Get Audit Trail
```http
GET /blockchain/audit?patient_id=P001&start_date=2024-01-01&end_date=2024-01-31
```

**Response:**
```json
{
  "patient_id": "P001",
  "audit_events": [
    {
      "event_type": "record_created",
      "timestamp": "2024-01-15T10:30:00Z",
      "provider_id": "DR001",
      "record_type": "lab_result",
      "block_index": 15,
      "record_hash": "abc123def456..."
    },
    {
      "event_type": "consent_granted",
      "timestamp": "2024-01-15T09:00:00Z",
      "provider_id": "DR001",
      "consent_type": "standard",
      "scope": ["lab_result", "diagnosis"]
    }
  ],
  "total_events": 8
}
```

## Error Responses

All endpoints return errors in a consistent format:

```json
{
  "error": "Error message",
  "code": "ERROR_CODE",
  "details": "Additional error details",
  "timestamp": "2024-01-15T10:30:00Z",
  "request_id": "req_123456789"
}
```

### Common Error Codes

| Code | Description | HTTP Status |
|------|-------------|-------------|
| `AUTH_REQUIRED` | Authentication required | 401 |
| `INSUFFICIENT_PERMISSIONS` | Insufficient permissions | 403 |
| `INVALID_INPUT` | Invalid input data | 400 |
| `RESOURCE_NOT_FOUND` | Resource not found | 404 |
| `RATE_LIMIT_EXCEEDED` | Rate limit exceeded | 429 |
| `COMPLIANCE_VIOLATION` | Compliance violation | 403 |
| `MODEL_UNAVAILABLE` | AI model unavailable | 503 |
| `BLOCKCHAIN_ERROR` | Blockchain operation failed | 500 |

## Rate Limits

| Endpoint Category | Rate Limit | Window |
|------------------|------------|--------|
| Standard API | 100 requests | 1 minute |
| AI Processing | 20 requests | 1 minute |
| Medical Imaging | 10 requests | 1 minute |
| Voice Processing | 30 requests | 1 minute |
| Blockchain Operations | 50 requests | 1 minute |

## WebSocket Endpoints

### Real-time Voice Consultation
```javascript
const ws = new WebSocket('wss://api.medoli.ai/voice/ws/consult_123456');

ws.onmessage = function(event) {
  const data = JSON.parse(event.data);
  
  if (data.type === 'transcription') {
    console.log('Transcription:', data.text);
  } else if (data.type === 'response') {
    console.log('AI Response:', data.text);
  }
};

// Send audio chunk
ws.send(JSON.stringify({
  type: 'audio_chunk',
  data: audioData
}));
```

## SDK Examples

### Python SDK
```python
from medoli import MedoliClient

client = MedoliClient(api_key="your_api_key")

# Medical query
result = await client.medical_query(
    query="What are diabetes symptoms?",
    patient_context={"age": 45}
)

# Image analysis
analysis = await client.analyze_image(
    image_path="xray.dcm",
    modality="xray"
)
```

### JavaScript SDK
```javascript
import { MedoliClient } from '@medoli/client';

const client = new MedoliClient({
  apiKey: 'your_api_key'
});

// Predictive analytics
const risk = await client.predictDiseaseRisk({
  patientData: patientData,
  diseaseType: 'diabetes'
});
```

### React Hook
```javascript
import { useMedoli } from '@medoli/react';

function MedicalApp() {
  const { medicalQuery, analyzeImage } = useMedoli();
  
  const handleQuery = async () => {
    const result = await medicalQuery({
      query: "What are diabetes symptoms?",
      patientContext: { age: 45 }
    });
  };
}
``` 