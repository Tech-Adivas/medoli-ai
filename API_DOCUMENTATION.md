# Medora AI API Documentation

## Base URL
```
http://localhost:8080/api
```

## Authentication
All API endpoints require JWT authentication except where noted. Include the JWT token in the Authorization header:
```
Authorization: Bearer <your-jwt-token>
```

## Medical AI Endpoints

### 1. Analyze Medical Image
Analyze medical images (X-Ray, ECG, etc.) using AI.

**Endpoint:** `POST /medical-ai/analyze-image`

**Content-Type:** `multipart/form-data`

**Parameters:**
- `file` (required): Medical image file (X-Ray, ECG, etc.)
- `reportType` (required): Type of medical report (X_RAY, ECG, ULTRASOUND, CT_SCAN, MRI)
- `patientId` (required): Patient ID
- `language` (optional): Language code (en, hi, ta, te, bn, mr, gu, kn, ml, pa, or, as)

**Response:**
```json
{
  "analysis": "Chest X-Ray analysis completed",
  "findings": "No significant abnormalities detected. Normal cardiac silhouette and clear lung fields.",
  "confidenceScore": 0.85,
  "severityLevel": "NORMAL",
  "recommendations": ["Continue regular health monitoring"],
  "medicalImage": {
    "id": 1,
    "imagePath": "/uploads/medical_images/abc123.jpg",
    "imageType": "X_RAY",
    "aiAnalysis": "Chest X-Ray analysis completed",
    "aiFindings": "No significant abnormalities detected",
    "confidenceScore": 0.85,
    "uploadedAt": "2024-01-15T10:30:00"
  }
}
```

### 2. Detect Symptoms
Detect symptoms from text description using NLP.

**Endpoint:** `POST /medical-ai/detect-symptoms`

**Content-Type:** `application/json`

**Request Body:**
```json
{
  "description": "I have been experiencing severe headache and fever for the past 3 days",
  "language": "en"
}
```

**Response:**
```json
{
  "symptoms": ["headache", "fever"],
  "severityLevel": "MODERATE",
  "recommendations": [
    "Schedule a doctor appointment soon",
    "Rest and monitor symptoms"
  ]
}
```

### 3. Categorize Symptoms
Categorize symptoms by severity level.

**Endpoint:** `POST /medical-ai/categorize-symptoms`

**Content-Type:** `application/json`

**Request Body:**
```json
{
  "symptoms": ["chest pain", "shortness of breath", "headache"]
}
```

**Response:**
```json
{
  "categorizedSymptoms": [
    {
      "symptom": "chest pain",
      "severity": "CRITICAL",
      "category": "EMERGENCY",
      "requiresImmediateAttention": true
    },
    {
      "symptom": "shortness of breath",
      "severity": "CRITICAL",
      "category": "EMERGENCY",
      "requiresImmediateAttention": true
    },
    {
      "symptom": "headache",
      "severity": "MODERATE",
      "category": "MODERATE",
      "requiresImmediateAttention": false
    }
  ],
  "overallSeverity": "CRITICAL",
  "requiresImmediateAttention": true,
  "recommendations": [
    "Seek immediate emergency medical attention",
    "Call emergency services immediately"
  ]
}
```

### 4. Generate Nutrition Suggestions
Generate personalized nutrition suggestions based on medical reports.

**Endpoint:** `POST /medical-ai/nutrition-suggestions`

**Content-Type:** `application/json`

**Request Body:**
```json
{
  "patientId": 123,
  "reportIds": [1, 2, 3]
}
```

**Response:**
```json
{
  "nutritionPlan": {
    "id": 1,
    "planName": "Diabetes Management Plan",
    "planDate": "2024-01-15T10:00:00",
    "validUntil": "2024-04-15T10:00:00",
    "healthConditions": "diabetes, hypertension",
    "dietaryRestrictions": "low sugar, low salt",
    "allergies": "nuts, shellfish"
  },
  "recommendations": [
    {
      "id": 1,
      "recommendationType": "DIET",
      "title": "Low Glycemic Index Foods",
      "description": "Include foods with low glycemic index like whole grains, legumes, and non-starchy vegetables",
      "priority": "HIGH"
    }
  ]
}
```

### 5. Analyze Blood Test Results
Analyze blood test results and provide insights.

**Endpoint:** `POST /medical-ai/analyze-blood-test`

**Content-Type:** `application/json`

**Request Body:**
```json
{
  "testResults": [
    {
      "testName": "hemoglobin",
      "testValue": "11.5",
      "normalRange": "12.0-17.0",
      "unit": "g/dL"
    },
    {
      "testName": "blood_sugar",
      "testValue": "150",
      "normalRange": "70-140",
      "unit": "mg/dL"
    }
  ]
}
```

**Response:**
```json
{
  "analysis": [
    "Low hemoglobin detected. Possible anemia.",
    "High blood sugar detected. Possible diabetes or prediabetes."
  ],
  "abnormalResults": [
    {
      "testName": "hemoglobin",
      "testValue": "11.5",
      "resultStatus": "LOW"
    },
    {
      "testName": "blood_sugar",
      "testValue": "150",
      "resultStatus": "HIGH"
    }
  ],
  "overallHealth": "ABNORMAL",
  "recommendations": [
    "Consider iron-rich diet or supplements",
    "Monitor blood sugar levels regularly"
  ]
}
```

### 6. Process Voice Input
Process voice input for rural areas with speech-to-text.

**Endpoint:** `POST /medical-ai/process-voice`

**Content-Type:** `multipart/form-data`

**Parameters:**
- `audioFile` (required): Audio file (MP3, WAV, etc.)
- `language` (required): Language code

**Response:**
```json
{
  "transcribedText": "मुझे सिरदर्द और बुखार है",
  "detectedSymptoms": ["headache", "fever"],
  "severityLevel": "MODERATE",
  "voiceResponse": "Moderate symptoms detected. Please schedule a doctor appointment.",
  "recommendations": [
    "Schedule a doctor appointment soon",
    "Rest and monitor symptoms"
  ]
}
```

### 7. Get Supported Languages
Get list of supported languages.

**Endpoint:** `GET /medical-ai/supported-languages`

**Response:**
```json
[
  {
    "code": "en",
    "nativeName": "English",
    "englishName": "English"
  },
  {
    "code": "hi",
    "nativeName": "हिंदी",
    "englishName": "Hindi"
  },
  {
    "code": "ta",
    "nativeName": "தமிழ்",
    "englishName": "Tamil"
  }
]
```

### 8. Get Health Tips
Get health tips for rural areas in specified language.

**Endpoint:** `GET /medical-ai/health-tips?language=hi`

**Response:**
```json
[
  {
    "title": "स्वच्छ पानी पिएं",
    "description": "हमेशा उबला या फ़िल्टर किया हुआ पानी पिएं"
  },
  {
    "title": "नियमित हाथ धोएं",
    "description": "खाने से पहले और शौच के बाद साबुन से हाथ धोएं"
  }
]
```

### 9. Get Emergency Contacts
Get emergency contact information for a specific location.

**Endpoint:** `GET /medical-ai/emergency-contacts?village=SampleVillage&district=SampleDistrict&state=SampleState`

**Response:**
```json
{
  "nearestHospital": "Government Hospital, SampleDistrict",
  "ambulanceNumber": "108",
  "policeNumber": "100",
  "fireNumber": "101",
  "localHealthWorker": "Contact local ASHA worker",
  "districtHospital": "District Hospital, SampleDistrict",
  "stateHelpline": "104"
}
```

## Telemedicine Endpoints

### 1. Create Session
Create a new telemedicine session.

**Endpoint:** `POST /telemedicine/sessions`

**Content-Type:** `application/json`

**Request Body:**
```json
{
  "patientId": 123,
  "doctorId": 456,
  "scheduledDate": "2024-01-15T14:00:00",
  "isEmergency": false
}
```

**Response:**
```json
{
  "id": 1,
  "sessionId": "TM-ABC12345",
  "patient": {
    "id": 123,
    "fullName": "John Doe"
  },
  "doctor": {
    "id": 456,
    "fullName": "Dr. Smith"
  },
  "sessionStatus": "SCHEDULED",
  "scheduledDate": "2024-01-15T14:00:00",
  "isEmergency": false,
  "createdAt": "2024-01-15T10:00:00"
}
```

### 2. Get Session
Get session details by session ID.

**Endpoint:** `GET /telemedicine/sessions/{sessionId}`

**Response:**
```json
{
  "id": 1,
  "sessionId": "TM-ABC12345",
  "patient": {
    "id": 123,
    "fullName": "John Doe"
  },
  "doctor": {
    "id": 456,
    "fullName": "Dr. Smith"
  },
  "sessionStatus": "IN_PROGRESS",
  "startTime": "2024-01-15T14:00:00",
  "sessionDurationMinutes": 15
}
```

### 3. Start Session
Start a telemedicine session.

**Endpoint:** `POST /telemedicine/sessions/{sessionId}/start`

**Response:**
```json
{
  "id": 1,
  "sessionId": "TM-ABC12345",
  "sessionStatus": "IN_PROGRESS",
  "startTime": "2024-01-15T14:00:00"
}
```

### 4. End Session
End a telemedicine session.

**Endpoint:** `POST /telemedicine/sessions/{sessionId}/end`

**Content-Type:** `application/json`

**Request Body:**
```json
{
  "diagnosis": "Common cold with mild fever",
  "prescriptionGiven": true,
  "followUpRequired": false
}
```

**Response:**
```json
{
  "id": 1,
  "sessionId": "TM-ABC12345",
  "sessionStatus": "COMPLETED",
  "endTime": "2024-01-15T14:30:00",
  "sessionDurationMinutes": 30,
  "doctorDiagnosis": "Common cold with mild fever",
  "prescriptionGiven": true
}
```

### 5. Get Available Doctors
Get list of available doctors.

**Endpoint:** `GET /telemedicine/doctors/available?specialization=cardiology&language=hi`

**Response:**
```json
[
  {
    "id": 456,
    "name": "Dr. Smith",
    "specialization": "Cardiology",
    "qualification": "MBBS, MD",
    "yearsOfExperience": 10,
    "languages": ["en", "hi"],
    "isAvailable": true,
    "rating": 4.5,
    "consultationFee": 500.0
  }
]
```

### 6. Get Emergency Doctors
Get list of emergency doctors.

**Endpoint:** `GET /telemedicine/doctors/emergency`

**Response:**
```json
[
  {
    "id": 789,
    "name": "Dr. Emergency",
    "specialization": "Emergency Medicine",
    "qualification": "MBBS, MD",
    "yearsOfExperience": 15,
    "languages": ["en", "hi", "ta"],
    "isAvailable": true,
    "rating": 4.8,
    "consultationFee": 1000.0
  }
]
```

### 7. Send Message
Send message in telemedicine session.

**Endpoint:** `POST /telemedicine/sessions/{sessionId}/messages`

**Content-Type:** `application/json`

**Request Body:**
```json
{
  "senderId": 123,
  "message": "Hello doctor, I have a question about my symptoms",
  "messageType": "TEXT"
}
```

**Response:**
```json
{
  "id": 1,
  "message": "Hello doctor, I have a question about my symptoms",
  "messageType": "TEXT",
  "timestamp": "2024-01-15T14:15:00",
  "isRead": false
}
```

### 8. Get Session Messages
Get all messages in a session.

**Endpoint:** `GET /telemedicine/sessions/{sessionId}/messages`

**Response:**
```json
[
  {
    "id": 1,
    "message": "Hello doctor, I have a question about my symptoms",
    "messageType": "TEXT",
    "timestamp": "2024-01-15T14:15:00",
    "isRead": true"
  },
  {
    "id": 2,
    "message": "Please describe your symptoms in detail",
    "messageType": "TEXT",
    "timestamp": "2024-01-15T14:16:00",
    "isRead": false"
  }
]
```

### 9. Get Session Statistics
Get statistics for a telemedicine session.

**Endpoint:** `GET /telemedicine/sessions/{sessionId}/statistics`

**Response:**
```json
{
  "sessionId": "TM-ABC12345",
  "duration": 30,
  "messageCount": 15,
  "participants": 2,
  "connectionQuality": "GOOD",
  "startTime": "2024-01-15T14:00:00",
  "endTime": "2024-01-15T14:30:00"
}
```

## Medical Report Endpoints

### 1. Create Medical Report
Create a new medical report.

**Endpoint:** `POST /medical-reports`

**Content-Type:** `application/json`

**Request Body:**
```json
{
  "patientId": 123,
  "doctorId": 456,
  "reportType": "BLOOD_TEST",
  "reportTitle": "Complete Blood Count",
  "symptoms": "Fatigue and weakness",
  "severityLevel": "MILD"
}
```

**Response:**
```json
{
  "id": 1,
  "patient": {
    "id": 123,
    "fullName": "John Doe"
  },
  "doctor": {
    "id": 456,
    "fullName": "Dr. Smith"
  },
  "reportType": "BLOOD_TEST",
  "reportTitle": "Complete Blood Count",
  "reportDate": "2024-01-15T10:00:00",
  "symptoms": "Fatigue and weakness",
  "severityLevel": "MILD",
  "isCritical": false,
  "requiresImmediateAttention": false
}
```

### 2. Get Medical Report
Get medical report by ID.

**Endpoint:** `GET /medical-reports/{id}`

**Response:**
```json
{
  "id": 1,
  "patient": {
    "id": 123,
    "fullName": "John Doe"
  },
  "doctor": {
    "id": 456,
    "fullName": "Dr. Smith"
  },
  "reportType": "BLOOD_TEST",
  "reportTitle": "Complete Blood Count",
  "reportDate": "2024-01-15T10:00:00",
  "symptoms": "Fatigue and weakness",
  "diagnosis": "Mild anemia",
  "recommendations": "Iron supplements recommended",
  "severityLevel": "MILD",
  "isCritical": false,
  "testResults": [
    {
      "id": 1,
      "testName": "hemoglobin",
      "testValue": "11.5",
      "normalRange": "12.0-17.0",
      "unit": "g/dL",
      "resultStatus": "LOW"
    }
  ]
}
```

### 3. Get Patient Reports
Get all medical reports for a patient.

**Endpoint:** `GET /medical-reports/patient/{patientId}`

**Response:**
```json
[
  {
    "id": 1,
    "reportType": "BLOOD_TEST",
    "reportTitle": "Complete Blood Count",
    "reportDate": "2024-01-15T10:00:00",
    "severityLevel": "MILD"
  },
  {
    "id": 2,
    "reportType": "X_RAY",
    "reportTitle": "Chest X-Ray",
    "reportDate": "2024-01-10T10:00:00",
    "severityLevel": "NORMAL"
  }
]
```

### 4. Get Critical Reports
Get all critical medical reports.

**Endpoint:** `GET /medical-reports/critical`

**Response:**
```json
[
  {
    "id": 3,
    "patient": {
      "id": 124,
      "fullName": "Jane Doe"
    },
    "reportType": "ECG",
    "reportTitle": "Emergency ECG",
    "reportDate": "2024-01-15T09:00:00",
    "severityLevel": "CRITICAL",
    "isCritical": true,
    "requiresImmediateAttention": true
  }
]
```

## User Management Endpoints

### 1. Register User
Register a new user.

**Endpoint:** `POST /auth/register`

**Content-Type:** `application/json`

**Request Body:**
```json
{
  "username": "johndoe",
  "password": "securepassword",
  "email": "john.doe@example.com",
  "fullName": "John Doe",
  "role": "PATIENT",
  "phoneNumber": "+91-9876543210",
  "village": "SampleVillage",
  "district": "SampleDistrict",
  "state": "SampleState",
  "preferredLanguage": "en"
}
```

**Response:**
```json
{
  "id": 123,
  "username": "johndoe",
  "email": "john.doe@example.com",
  "fullName": "John Doe",
  "role": "PATIENT",
  "isActive": true,
  "isVerified": false,
  "createdAt": "2024-01-15T10:00:00"
}
```

### 2. Login
Authenticate user and get JWT token.

**Endpoint:** `POST /auth/login`

**Content-Type:** `application/json`

**Request Body:**
```json
{
  "username": "johndoe",
  "password": "securepassword"
}
```

**Response:**
```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refreshToken": "refresh-token-here",
  "user": {
    "id": 123,
    "username": "johndoe",
    "fullName": "John Doe",
    "role": "PATIENT",
    "email": "john.doe@example.com"
  }
}
```

### 3. Get User Profile
Get current user profile.

**Endpoint:** `GET /users/profile`

**Response:**
```json
{
  "id": 123,
  "username": "johndoe",
  "email": "john.doe@example.com",
  "fullName": "John Doe",
  "role": "PATIENT",
  "phoneNumber": "+91-9876543210",
  "dateOfBirth": "1990-01-01T00:00:00",
  "gender": "MALE",
  "bloodGroup": "O+",
  "address": "Sample Address",
  "village": "SampleVillage",
  "district": "SampleDistrict",
  "state": "SampleState",
  "pincode": "123456",
  "preferredLanguage": "en",
  "isActive": true,
  "isVerified": true
}
```

## Error Responses

All endpoints may return the following error responses:

### 400 Bad Request
```json
{
  "error": "Bad Request",
  "message": "Invalid request parameters",
  "timestamp": "2024-01-15T10:00:00"
}
```

### 401 Unauthorized
```json
{
  "error": "Unauthorized",
  "message": "Invalid or missing authentication token",
  "timestamp": "2024-01-15T10:00:00"
}
```

### 403 Forbidden
```json
{
  "error": "Forbidden",
  "message": "Insufficient permissions to access this resource",
  "timestamp": "2024-01-15T10:00:00"
}
```

### 404 Not Found
```json
{
  "error": "Not Found",
  "message": "Resource not found",
  "timestamp": "2024-01-15T10:00:00"
}
```

### 500 Internal Server Error
```json
{
  "error": "Internal Server Error",
  "message": "An unexpected error occurred",
  "timestamp": "2024-01-15T10:00:00"
}
```

## Rate Limiting

API endpoints are rate-limited to prevent abuse:
- **General endpoints**: 100 requests per minute per IP
- **Authentication endpoints**: 10 requests per minute per IP
- **File upload endpoints**: 20 requests per minute per IP

## Pagination

List endpoints support pagination with the following query parameters:
- `page`: Page number (default: 0)
- `size`: Page size (default: 20, max: 100)
- `sort`: Sort field (default: id)
- `direction`: Sort direction (asc/desc, default: desc)

**Example:**
```
GET /medical-reports/patient/123?page=0&size=10&sort=reportDate&direction=desc
```

## WebSocket Endpoints

### Connect to WebSocket
```
ws://localhost:8080/ws
```

### Subscribe to Topics
- `/topic/telemedicine/{sessionId}` - Session messages
- `/user/queue/private-message` - Private messages
- `/topic/telemedicine/{sessionId}/participants` - Participant updates

### Send Messages
- `/app/telemedicine/message` - Send session message
- `/app/telemedicine/private-message` - Send private message
- `/app/telemedicine/join-session` - Join session
- `/app/telemedicine/leave-session` - Leave session 