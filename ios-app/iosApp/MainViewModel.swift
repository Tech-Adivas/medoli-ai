import Foundation
import Combine
import Speech
import AVFoundation

class MainViewModel: ObservableObject {
    @Published var messages: [ChatMessage] = []
    @Published var isLoading = false
    @Published var healthMetrics: [HealthMetric] = []
    @Published var medicalAnalyses: [MedicalAnalysis] = []
    @Published var isVoiceRecording = false
    @Published var voiceTranscription = ""
    @Published var selectedLanguage = "en"
    
    private var speechRecognizer: SFSpeechRecognizer?
    private var recognitionRequest: SFSpeechAudioBufferRecognitionRequest?
    private var recognitionTask: SFSpeechRecognitionTask?
    private let audioEngine = AVAudioEngine()
    private let apiService = ApiService()
    
    init() {
        loadInitialData()
        setupSpeechRecognition()
    }
    
    private func loadInitialData() {
        loadHealthMetrics()
        loadRecentAnalyses()
    }
    
    private func setupSpeechRecognition() {
        speechRecognizer = SFSpeechRecognizer(locale: Locale(identifier: selectedLanguage))
        
        SFSpeechRecognizer.requestAuthorization { authStatus in
            DispatchQueue.main.async {
                switch authStatus {
                case .authorized:
                    break
                case .denied, .restricted, .notDetermined:
                    print("Speech recognition not authorized")
                @unknown default:
                    break
                }
            }
        }
    }
    
    func sendMessage(_ message: String, language: String) {
        guard !message.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else { return }
        
        let userMessage = ChatMessage(
            id: UUID().uuidString,
            text: message,
            isFromUser: true,
            timestamp: Date().timeIntervalSince1970,
            language: language
        )
        
        messages.append(userMessage)
        
        isLoading = true
        
        Task {
            do {
                let response = try await apiService.sendChatMessage(message: message, language: language)
                
                DispatchQueue.main.async {
                    let aiMessage = ChatMessage(
                        id: UUID().uuidString,
                        text: response.response,
                        isFromUser: false,
                        timestamp: Date().timeIntervalSince1970,
                        language: language,
                        confidence: response.confidence
                    )
                    
                    self.messages.append(aiMessage)
                    self.isLoading = false
                }
            } catch {
                DispatchQueue.main.async {
                    let errorMessage = ChatMessage(
                        id: UUID().uuidString,
                        text: "Sorry, I couldn't process your message. Please try again.",
                        isFromUser: false,
                        timestamp: Date().timeIntervalSince1970,
                        language: language,
                        isError: true
                    )
                    self.messages.append(errorMessage)
                    self.isLoading = false
                }
            }
        }
    }
    
    func startSpeechRecognition(language: String) {
        guard let speechRecognizer = speechRecognizer, speechRecognizer.isAvailable else {
            return
        }
        
        isVoiceRecording = true
        
        recognitionRequest = SFSpeechAudioBufferRecognitionRequest()
        
        let inputNode = audioEngine.inputNode
        
        guard let recognitionRequest = recognitionRequest else {
            fatalError("Unable to create recognition request")
        }
        
        recognitionRequest.shouldReportPartialResults = true
        
        recognitionTask = speechRecognizer.recognitionTask(with: recognitionRequest) { result, error in
            var isFinal = false
            
            if let result = result {
                DispatchQueue.main.async {
                    self.voiceTranscription = result.bestTranscription.formattedString
                }
                isFinal = result.isFinal
            }
            
            if error != nil || isFinal {
                self.audioEngine.stop()
                inputNode.removeTap(onBus: 0)
                
                self.recognitionRequest = nil
                self.recognitionTask = nil
                
                DispatchQueue.main.async {
                    self.isVoiceRecording = false
                    if !self.voiceTranscription.isEmpty {
                        self.sendMessage(self.voiceTranscription, language: language)
                        self.voiceTranscription = ""
                    }
                }
            }
        }
        
        let recordingFormat = inputNode.outputFormat(forBus: 0)
        inputNode.installTap(onBus: 0, bufferSize: 1024, format: recordingFormat) { buffer, _ in
            self.recognitionRequest?.append(buffer)
        }
        
        audioEngine.prepare()
        
        do {
            try audioEngine.start()
        } catch {
            print("Audio engine couldn't start: \(error)")
            isVoiceRecording = false
        }
    }
    
    func stopSpeechRecognition() {
        audioEngine.stop()
        recognitionRequest?.endAudio()
        isVoiceRecording = false
    }
    
    func analyzeMedicalImage(imageData: Data, analysisType: String) {
        isLoading = true
        
        Task {
            do {
                let analysis = try await apiService.analyzeMedicalImage(imageData: imageData, analysisType: analysisType)
                
                DispatchQueue.main.async {
                    let medicalAnalysis = MedicalAnalysis(
                        id: UUID().uuidString,
                        type: analysisType,
                        result: analysis.analysis,
                        confidence: analysis.confidence,
                        severity: analysis.severity,
                        recommendations: analysis.recommendations,
                        timestamp: Date().timeIntervalSince1970,
                        imageUri: nil
                    )
                    
                    self.medicalAnalyses.insert(medicalAnalysis, at: 0)
                    self.isLoading = false
                }
            } catch {
                DispatchQueue.main.async {
                    self.isLoading = false
                }
            }
        }
    }
    
    private func loadHealthMetrics() {
        Task {
            do {
                let metrics = try await apiService.getHealthMetrics()
                DispatchQueue.main.async {
                    self.healthMetrics = metrics
                }
            } catch {
                print("Failed to load health metrics: \(error)")
            }
        }
    }
    
    private func loadRecentAnalyses() {
        Task {
            do {
                let analyses = try await apiService.getRecentAnalyses()
                DispatchQueue.main.async {
                    self.medicalAnalyses = analyses
                }
            } catch {
                print("Failed to load recent analyses: \(error)")
            }
        }
    }
    
    func refreshData() {
        loadHealthMetrics()
        loadRecentAnalyses()
    }
    
    func clearMessages() {
        messages.removeAll()
    }
    
    func setLanguage(_ language: String) {
        selectedLanguage = language
        speechRecognizer = SFSpeechRecognizer(locale: Locale(identifier: language))
    }
    
    func getEmergencyContacts() {
        Task {
            do {
                let contacts = try await apiService.getEmergencyContacts()
            } catch {
                print("Failed to get emergency contacts: \(error)")
            }
        }
    }
    
    func getHealthTips(language: String) {
        Task {
            do {
                let tips = try await apiService.getHealthTips(language: language)
            } catch {
                print("Failed to get health tips: \(error)")
            }
        }
    }
}
