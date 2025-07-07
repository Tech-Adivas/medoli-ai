import Foundation

class ApiService: ObservableObject {
    private let baseURL = "http://localhost:8000/"
    
    func sendChatMessage(message: String, language: String) async throws -> ChatResponse {
        guard let url = URL(string: "\(baseURL)api/conversation/chat") else {
            throw URLError(.badURL)
        }
        
        let request = ChatRequest(message: message, language: language)
        
        var urlRequest = URLRequest(url: url)
        urlRequest.httpMethod = "POST"
        urlRequest.setValue("application/json", forHTTPHeaderField: "Content-Type")
        
        do {
            urlRequest.httpBody = try JSONEncoder().encode(request)
            
            let (data, _) = try await URLSession.shared.data(for: urlRequest)
            let response = try JSONDecoder().decode(ChatResponse.self, from: data)
            
            return response
        } catch {
            return ChatResponse(response: "I'm sorry, I couldn't process your request right now.", confidence: 0.0, language: language)
        }
    }
    
    func analyzeMedicalImage(imageData: Data, analysisType: String) async throws -> MedicalImageAnalysisResponse {
        try await Task.sleep(nanoseconds: 2_000_000_000)
        
        return MedicalImageAnalysisResponse(
            analysis: "Sample medical analysis for \(analysisType)",
            confidence: 0.85,
            severity: "moderate",
            recommendations: [
                "Consult with a healthcare professional",
                "Monitor symptoms closely",
                "Follow up in 2 weeks"
            ]
        )
    }
    
    func getHealthMetrics() async throws -> [HealthMetric] {
        try await Task.sleep(nanoseconds: 1_000_000_000)
        
        return [
            HealthMetric(
                id: "1",
                name: "Blood Pressure",
                value: "120/80",
                unit: "mmHg",
                status: "normal",
                timestamp: Date().timeIntervalSince1970,
                description: "Normal blood pressure reading"
            ),
            HealthMetric(
                id: "2",
                name: "Heart Rate",
                value: "72",
                unit: "bpm",
                status: "normal",
                timestamp: Date().timeIntervalSince1970,
                description: "Resting heart rate"
            ),
            HealthMetric(
                id: "3",
                name: "Temperature",
                value: "98.6",
                unit: "°F",
                status: "normal",
                timestamp: Date().timeIntervalSince1970,
                description: "Body temperature"
            )
        ]
    }
    
    func getRecentAnalyses() async throws -> [MedicalAnalysis] {
        try await Task.sleep(nanoseconds: 1_000_000_000)
        
        return [
            MedicalAnalysis(
                id: "1",
                type: "X-Ray",
                result: "Chest X-ray shows normal lung fields",
                confidence: 0.92,
                severity: "normal",
                recommendations: ["No immediate action required"],
                timestamp: Date().timeIntervalSince1970 - 86400,
                imageUri: nil
            )
        ]
    }
    
    func getHealthTips(language: String) async throws -> [HealthTip] {
        return getDefaultHealthTips(language: language)
    }
    
    func getEmergencyContacts() async throws -> [EmergencyContact] {
        return getDefaultEmergencyContacts()
    }
    
    private func getDefaultHealthTips(language: String) -> [HealthTip] {
        switch language {
        case "hi":
            return [
                HealthTip(title: "स्वच्छ पानी पिएं", description: "हमेशा उबला या फ़िल्टर किया हुआ पानी पिएं", category: "स्वच्छता"),
                HealthTip(title: "नियमित व्यायाम करें", description: "रोज कम से कम 30 मिनट पैदल चलें", category: "व्यायाम")
            ]
        default:
            return [
                HealthTip(title: "Drink Clean Water", description: "Always drink boiled or filtered water", category: "Hygiene"),
                HealthTip(title: "Exercise Regularly", description: "Walk for at least 30 minutes daily", category: "Exercise")
            ]
        }
    }
    
    private func getDefaultEmergencyContacts() -> [EmergencyContact] {
        return [
            EmergencyContact(name: "Ambulance", number: "108", type: "emergency"),
            EmergencyContact(name: "Police", number: "100", type: "emergency"),
            EmergencyContact(name: "Fire", number: "101", type: "emergency")
        ]
    }
}
