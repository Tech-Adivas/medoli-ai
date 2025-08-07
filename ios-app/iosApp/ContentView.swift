import SwiftUI
import AVFoundation
import Speech

struct ContentView: View {
    @StateObject private var viewModel = MainViewModel()
    @State private var selectedTab = 0
    @State private var messageText = ""
    @State private var isListening = false
    @State private var selectedLanguage = "en"
    
    let languages = [
        ("en", "English"),
        ("hi", "हिंदी"),
        ("ta", "தமிழ்"),
        ("te", "తెలుగు"),
        ("bn", "বাংলা"),
        ("mr", "मराठी"),
        ("gu", "ગુજરાતી"),
        ("kn", "ಕನ್ನಡ"),
        ("ml", "മലയാളം"),
        ("pa", "ਪੰਜਾਬੀ"),
        ("or", "ଓଡ଼ିଆ"),
        ("as", "অসমীয়া")
    ]
    
    var body: some View {
        TabView(selection: $selectedTab) {
            ChatView(
                viewModel: viewModel,
                messageText: $messageText,
                isListening: $isListening,
                selectedLanguage: $selectedLanguage,
                languages: languages
            )
            .tabItem {
                Image(systemName: "message.fill")
                Text("Chat")
            }
            .tag(0)
            
            HealthView(viewModel: viewModel)
                .tabItem {
                    Image(systemName: "heart.fill")
                    Text("Health")
                }
                .tag(1)
            
            CameraView(viewModel: viewModel)
                .tabItem {
                    Image(systemName: "camera.fill")
                    Text("Camera")
                }
                .tag(2)
            
            ProfileView(viewModel: viewModel)
                .tabItem {
                    Image(systemName: "person.fill")
                    Text("Profile")
                }
                .tag(3)
        }
        .accentColor(.blue)
    }
}

struct ChatView: View {
    @ObservedObject var viewModel: MainViewModel
    @Binding var messageText: String
    @Binding var isListening: Bool
    @Binding var selectedLanguage: String
    let languages: [(String, String)]
    
    var body: some View {
        NavigationView {
            VStack(spacing: 0) {
                // Language selector
                ScrollView(.horizontal, showsIndicators: false) {
                    HStack(spacing: 12) {
                        ForEach(languages, id: \.0) { code, name in
                            LanguageChip(
                                title: name,
                                isSelected: selectedLanguage == code
                            ) {
                                selectedLanguage = code
                            }
                        }
                    }
                    .padding(.horizontal, 16)
                }
                .padding(.vertical, 8)
                .background(Color(.systemGray6))
                
                // Messages
                ScrollViewReader { proxy in
                    ScrollView {
                        LazyVStack(spacing: 12) {
                            ForEach(viewModel.messages) { message in
                                MessageBubble(message: message)
                                    .id(message.id)
                            }
                        }
                        .padding(.horizontal, 16)
                        .padding(.vertical, 8)
                    }
                    .onChange(of: viewModel.messages.count) { _ in
                        if let lastMessage = viewModel.messages.last {
                            withAnimation(.easeInOut(duration: 0.3)) {
                                proxy.scrollTo(lastMessage.id, anchor: .bottom)
                            }
                        }
                    }
                }
                
                // Input area
                VStack(spacing: 0) {
                    Divider()
                    HStack(spacing: 12) {
                        // Voice button
                        Button(action: {
                            isListening.toggle()
                            if isListening {
                                viewModel.startSpeechRecognition(language: selectedLanguage)
                            } else {
                                viewModel.stopSpeechRecognition()
                            }
                        }) {
                            Image(systemName: isListening ? "mic.fill" : "mic")
                                .font(.title2)
                                .foregroundColor(isListening ? .red : .blue)
                                .frame(width: 44, height: 44)
                                .background(
                                    Circle()
                                        .fill(isListening ? Color.red.opacity(0.1) : Color.blue.opacity(0.1))
                                )
                        }
                        
                        // Text input
                        TextField("Type your message...", text: $messageText)
                            .textFieldStyle(RoundedBorderTextFieldStyle())
                            .onSubmit {
                                sendMessage()
                            }
                        
                        // Send button
                        Button(action: sendMessage) {
                            Image(systemName: "arrow.up.circle.fill")
                                .font(.title2)
                                .foregroundColor(.blue)
                        }
                        .disabled(messageText.isEmpty)
                    }
                    .padding(.horizontal, 16)
                    .padding(.vertical, 12)
                }
                .background(Color(.systemBackground))
            }
            .navigationTitle("Medora AI")
            .navigationBarTitleDisplayMode(.large)
            .toolbar {
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button(action: {
                        // Settings
                    }) {
                        Image(systemName: "gearshape.fill")
                    }
                }
            }
        }
    }
    
    private func sendMessage() {
        guard !messageText.isEmpty else { return }
        viewModel.sendMessage(messageText, language: selectedLanguage)
        messageText = ""
    }
}

struct LanguageChip: View {
    let title: String
    let isSelected: Bool
    let action: () -> Void
    
    var body: some View {
        Button(action: action) {
            Text(title)
                .font(.caption)
                .fontWeight(.medium)
                .padding(.horizontal, 12)
                .padding(.vertical, 6)
                .background(
                    RoundedRectangle(cornerRadius: 16)
                        .fill(isSelected ? Color.blue : Color(.systemGray5))
                )
                .foregroundColor(isSelected ? .white : .primary)
        }
    }
}

struct MessageBubble: View {
    let message: ChatMessage
    
    var body: some View {
        HStack {
            if message.isUser {
                Spacer()
            }
            
            VStack(alignment: message.isUser ? .trailing : .leading, spacing: 4) {
                Text(message.text)
                    .padding(.horizontal, 16)
                    .padding(.vertical, 12)
                    .background(
                        RoundedRectangle(cornerRadius: 20)
                            .fill(message.isUser ? Color.blue : Color(.systemGray5))
                    )
                    .foregroundColor(message.isUser ? .white : .primary)
                
                if let timestamp = message.timestamp {
                    Text(timestamp)
                        .font(.caption2)
                        .foregroundColor(.secondary)
                        .padding(.horizontal, 4)
                }
            }
            
            if !message.isUser {
                Spacer()
            }
        }
    }
}

struct HealthView: View {
    @ObservedObject var viewModel: MainViewModel
    
    var body: some View {
        NavigationView {
            ScrollView {
                LazyVStack(spacing: 16) {
                    ForEach(healthOptions) { option in
                        HealthOptionCard(option: option)
                    }
                }
                .padding(16)
            }
            .navigationTitle("Health Dashboard")
            .navigationBarTitleDisplayMode(.large)
        }
    }
    
    private let healthOptions = [
        HealthOption(
            id: "symptoms",
            title: "Symptom Analysis",
            description: "Analyze your symptoms with AI",
            icon: "heart.text.square.fill",
            color: .red
        ),
        HealthOption(
            id: "reports",
            title: "Medical Reports",
            description: "View and analyze medical reports",
            icon: "doc.text.fill",
            color: .blue
        ),
        HealthOption(
            id: "nutrition",
            title: "Nutrition Guide",
            description: "Get personalized nutrition advice",
            icon: "leaf.fill",
            color: .green
        ),
        HealthOption(
            id: "emergency",
            title: "Emergency Contacts",
            description: "Quick access to emergency services",
            icon: "exclamationmark.triangle.fill",
            color: .orange
        )
    ]
}

struct HealthOption: Identifiable {
    let id: String
    let title: String
    let description: String
    let icon: String
    let color: Color
}

struct HealthOptionCard: View {
    let option: HealthOption
    
    var body: some View {
        Button(action: {
            // Handle option tap
        }) {
            HStack(spacing: 16) {
                Image(systemName: option.icon)
                    .font(.title2)
                    .foregroundColor(option.color)
                    .frame(width: 40, height: 40)
                    .background(
                        Circle()
                            .fill(option.color.opacity(0.1))
                    )
                
                VStack(alignment: .leading, spacing: 4) {
                    Text(option.title)
                        .font(.headline)
                        .fontWeight(.semibold)
                        .foregroundColor(.primary)
                    
                    Text(option.description)
                        .font(.subheadline)
                        .foregroundColor(.secondary)
                }
                
                Spacer()
                
                Image(systemName: "chevron.right")
                    .font(.caption)
                    .foregroundColor(.secondary)
            }
            .padding(16)
            .background(
                RoundedRectangle(cornerRadius: 12)
                    .fill(Color(.systemBackground))
                    .shadow(color: .black.opacity(0.05), radius: 2, x: 0, y: 1)
            )
        }
        .buttonStyle(PlainButtonStyle())
    }
}

struct CameraView: View {
    @ObservedObject var viewModel: MainViewModel
    @State private var showingImagePicker = false
    @State private var showingCamera = false
    
    var body: some View {
        NavigationView {
            VStack(spacing: 24) {
                Spacer()
                
                VStack(spacing: 16) {
                    Image(systemName: "camera.fill")
                        .font(.system(size: 64))
                        .foregroundColor(.blue)
                    
                    Text("Medical Image Analysis")
                        .font(.title2)
                        .fontWeight(.semibold)
                    
                    Text("Capture or select medical images for AI analysis")
                        .font(.subheadline)
                        .foregroundColor(.secondary)
                        .multilineTextAlignment(.center)
                }
                .padding(.horizontal, 32)
                
                Spacer()
                
                VStack(spacing: 16) {
                    Button(action: {
                        showingCamera = true
                    }) {
                        HStack {
                            Image(systemName: "camera")
                            Text("Capture Image")
                        }
                        .font(.headline)
                        .foregroundColor(.white)
                        .frame(maxWidth: .infinity)
                        .padding()
                        .background(
                            RoundedRectangle(cornerRadius: 12)
                                .fill(Color.blue)
                        )
                    }
                    
                    Button(action: {
                        showingImagePicker = true
                    }) {
                        HStack {
                            Image(systemName: "photo.on.rectangle")
                            Text("Select from Gallery")
                        }
                        .font(.headline)
                        .foregroundColor(.blue)
                        .frame(maxWidth: .infinity)
                        .padding()
                        .background(
                            RoundedRectangle(cornerRadius: 12)
                                .stroke(Color.blue, lineWidth: 2)
                        )
                    }
                }
                .padding(.horizontal, 32)
                
                Spacer()
            }
            .navigationTitle("Camera")
            .navigationBarTitleDisplayMode(.large)
        }
        .sheet(isPresented: $showingImagePicker) {
            ImagePicker(sourceType: .photoLibrary)
        }
        .sheet(isPresented: $showingCamera) {
            ImagePicker(sourceType: .camera)
        }
    }
}

struct ProfileView: View {
    @ObservedObject var viewModel: MainViewModel
    
    var body: some View {
        NavigationView {
            ScrollView {
                VStack(spacing: 24) {
                    // Profile header
                    VStack(spacing: 16) {
                        Image(systemName: "person.circle.fill")
                            .font(.system(size: 80))
                            .foregroundColor(.blue)
                        
                        VStack(spacing: 4) {
                            Text("User Name")
                                .font(.title2)
                                .fontWeight(.semibold)
                            
                            Text("user@example.com")
                                .font(.subheadline)
                                .foregroundColor(.secondary)
                        }
                    }
                    .padding(.top, 16)
                    
                    // Profile options
                    VStack(spacing: 0) {
                        ForEach(profileOptions) { option in
                            ProfileOptionRow(option: option)
                            
                            if option.id != profileOptions.last?.id {
                                Divider()
                                    .padding(.leading, 56)
                            }
                        }
                    }
                    .background(
                        RoundedRectangle(cornerRadius: 12)
                            .fill(Color(.systemBackground))
                            .shadow(color: .black.opacity(0.05), radius: 2, x: 0, y: 1)
                    )
                    .padding(.horizontal, 16)
                    
                    // Logout button
                    Button(action: {
                        // Handle logout
                    }) {
                        HStack {
                            Image(systemName: "rectangle.portrait.and.arrow.right")
                            Text("Logout")
                        }
                        .font(.headline)
                        .foregroundColor(.red)
                        .frame(maxWidth: .infinity)
                        .padding()
                        .background(
                            RoundedRectangle(cornerRadius: 12)
                                .stroke(Color.red, lineWidth: 2)
                        )
                    }
                    .padding(.horizontal, 16)
                }
            }
            .navigationTitle("Profile")
            .navigationBarTitleDisplayMode(.large)
        }
    }
    
    private let profileOptions = [
        ProfileOption(
            id: "personal",
            title: "Personal Information",
            description: "Update your profile details",
            icon: "person.fill"
        ),
        ProfileOption(
            id: "history",
            title: "Medical History",
            description: "View your medical records",
            icon: "clock.fill"
        ),
        ProfileOption(
            id: "privacy",
            title: "Privacy Settings",
            description: "Manage your privacy preferences",
            icon: "lock.fill"
        ),
        ProfileOption(
            id: "help",
            title: "Help & Support",
            description: "Get help and contact support",
            icon: "questionmark.circle.fill"
        )
    ]
}

struct ProfileOption: Identifiable {
    let id: String
    let title: String
    let description: String
    let icon: String
}

struct ProfileOptionRow: View {
    let option: ProfileOption
    
    var body: some View {
        Button(action: {
            // Handle option tap
        }) {
            HStack(spacing: 16) {
                Image(systemName: option.icon)
                    .font(.title3)
                    .foregroundColor(.blue)
                    .frame(width: 24, height: 24)
                
                VStack(alignment: .leading, spacing: 2) {
                    Text(option.title)
                        .font(.headline)
                        .fontWeight(.medium)
                        .foregroundColor(.primary)
                    
                    Text(option.description)
                        .font(.subheadline)
                        .foregroundColor(.secondary)
                }
                
                Spacer()
                
                Image(systemName: "chevron.right")
                    .font(.caption)
                    .foregroundColor(.secondary)
            }
            .padding(.horizontal, 16)
            .padding(.vertical, 12)
        }
        .buttonStyle(PlainButtonStyle())
    }
}

struct ImagePicker: UIViewControllerRepresentable {
    let sourceType: UIImagePickerController.SourceType
    
    func makeUIViewController(context: Context) -> UIImagePickerController {
        let picker = UIImagePickerController()
        picker.sourceType = sourceType
        picker.delegate = context.coordinator
        return picker
    }
    
    func updateUIViewController(_ uiViewController: UIImagePickerController, context: Context) {}
    
    func makeCoordinator() -> Coordinator {
        Coordinator(self)
    }
    
    class Coordinator: NSObject, UIImagePickerControllerDelegate, UINavigationControllerDelegate {
        let parent: ImagePicker
        
        init(_ parent: ImagePicker) {
            self.parent = parent
        }
        
        func imagePickerController(_ picker: UIImagePickerController, didFinishPickingMediaWithInfo info: [UIImagePickerController.InfoKey : Any]) {
            if let image = info[.originalImage] as? UIImage {
                // Handle selected image
            }
            picker.dismiss(animated: true)
        }
        
        func imagePickerControllerDidCancel(_ picker: UIImagePickerController) {
            picker.dismiss(animated: true)
        }
    }
}

// Data models
struct ChatMessage: Identifiable {
    let id = UUID()
    let text: String
    let isUser: Bool
    let timestamp: String?
}

// ViewModel
class MainViewModel: ObservableObject {
    @Published var messages: [ChatMessage] = []
    private var speechRecognizer: SFSpeechRecognizer?
    private var recognitionRequest: SFSpeechAudioBufferRecognitionRequest?
    private var recognitionTask: SFSpeechRecognitionTask?
    private let audioEngine = AVAudioEngine()
    
    init() {
        setupSpeechRecognition()
        addWelcomeMessage()
    }
    
    private func setupSpeechRecognition() {
        speechRecognizer = SFSpeechRecognizer(locale: Locale(identifier: "en-US"))
        
        SFSpeechRecognizer.requestAuthorization { status in
            DispatchQueue.main.async {
                // Handle authorization status
            }
        }
    }
    
    private func addWelcomeMessage() {
        let welcomeMessage = ChatMessage(
            text: "Hello! I'm Medora, your AI healthcare assistant. How can I help you today?",
            isUser: false,
            timestamp: formatTimestamp(Date())
        )
        messages.append(welcomeMessage)
    }
    
    func sendMessage(_ text: String, language: String) {
        let userMessage = ChatMessage(
            text: text,
            isUser: true,
            timestamp: formatTimestamp(Date())
        )
        messages.append(userMessage)
        
        // Simulate AI response
        DispatchQueue.main.asyncAfter(deadline: .now() + 1) {
            let aiResponse = ChatMessage(
                text: "I understand you said: '\(text)'. This is a simulated response. In the real app, this would be processed by the AI backend.",
                isUser: false,
                timestamp: self.formatTimestamp(Date())
            )
            self.messages.append(aiResponse)
        }
    }
    
    func startSpeechRecognition(language: String) {
        guard let speechRecognizer = speechRecognizer, speechRecognizer.isAvailable else {
            return
        }
        
        if audioEngine.isRunning {
            audioEngine.stop()
            recognitionRequest?.endAudio()
            return
        }
        
        let audioSession = AVAudioSession.sharedInstance()
        do {
            try audioSession.setCategory(.record, mode: .measurement, options: .dontDeactivateOnSilence)
            try audioSession.setActive(true, options: .notifyOthersOnDeactivation)
        } catch {
            return
        }
        
        recognitionRequest = SFSpeechAudioBufferRecognitionRequest()
        
        let inputNode = audioEngine.inputNode
        guard let recognitionRequest = recognitionRequest else {
            return
        }
        
        recognitionRequest.shouldReportPartialResults = true
        
        recognitionTask = speechRecognizer.recognitionTask(with: recognitionRequest) { result, error in
            if let result = result {
                // Handle recognized text
                print("Recognized: \(result.bestTranscription.formattedString)")
            }
        }
        
        let recordingFormat = inputNode.outputFormat(forBus: 0)
        inputNode.installTap(onBus: 0, bufferSize: 1024, format: recordingFormat) { buffer, _ in
            recognitionRequest.append(buffer)
        }
        
        audioEngine.prepare()
        
        do {
            try audioEngine.start()
        } catch {
            return
        }
    }
    
    func stopSpeechRecognition() {
        audioEngine.stop()
        recognitionRequest?.endAudio()
    }
    
    private func formatTimestamp(_ date: Date) -> String {
        let formatter = DateFormatter()
        formatter.timeStyle = .short
        return formatter.string(from: date)
    }
}

struct ContentView_Previews: PreviewProvider {
    static var previews: some View {
        ContentView()
    }
} 