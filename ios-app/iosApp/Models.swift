import Foundation

struct ChatMessage: Identifiable, Codable {
    let id: String
    let text: String
    let isFromUser: Bool
    let timestamp: TimeInterval
    let language: String
    let confidence: Float?
    let isError: Bool
    
    init(id: String, text: String, isFromUser: Bool, timestamp: TimeInterval, language: String, confidence: Float? = nil, isError: Bool = false) {
        self.id = id
        self.text = text
        self.isFromUser = isFromUser
        self.timestamp = timestamp
        self.language = language
        self.confidence = confidence
        self.isError = isError
    }
}

struct HealthMetric: Identifiable, Codable {
    let id: String
    let name: String
    let value: String
    let unit: String
    let status: String
    let timestamp: TimeInterval
    let description: String?
}

struct MedicalAnalysis: Identifiable, Codable {
    let id: String
    let type: String
    let result: String
    let confidence: Float
    let severity: String
    let recommendations: [String]
    let timestamp: TimeInterval
    let imageUri: String?
}

struct ChatResponse: Codable {
    let response: String
    let confidence: Float
    let language: String
}

struct MedicalImageAnalysisResponse: Codable {
    let analysis: String
    let confidence: Float
    let severity: String
    let recommendations: [String]
}

struct EmergencyContact: Codable {
    let name: String
    let number: String
    let type: String
}

struct HealthTip: Codable {
    let title: String
    let description: String
    let category: String
}

struct ChatRequest: Codable {
    let message: String
    let language: String
    let context: [String: String]
    
    init(message: String, language: String, context: [String: String] = [:]) {
        self.message = message
        self.language = language
        self.context = context
    }
}
