import SwiftUI
import LocalAuthentication
import AuthenticationServices
import GoogleSignIn

struct AuthenticationView: View {
    @StateObject private var viewModel = AuthenticationViewModel()
    @Environment(\.colorScheme) var colorScheme
    
    var body: some View {
        NavigationView {
            ScrollView {
                VStack(spacing: 24) {
                    // Logo and Title
                    VStack(spacing: 16) {
                        Image(systemName: "shield.fill")
                            .resizable()
                            .aspectRatio(contentMode: .fit)
                            .frame(width: 64, height: 64)
                            .foregroundColor(.accentColor)
                        
                        Text("Welcome to Medoli AI")
                            .font(.title)
                            .fontWeight(.bold)
                        
                        Text("Secure access to your healthcare platform")
                            .font(.subheadline)
                            .foregroundColor(.secondary)
                            .multilineTextAlignment(.center)
                    }
                    
                    // Biometric Authentication
                    if viewModel.biometricType != .none {
                        Button(action: viewModel.authenticateWithBiometrics) {
                            HStack {
                                Image(systemName: viewModel.biometricType == .faceID ? "faceid" : "touchid")
                                Text(viewModel.biometricType == .faceID ? "Sign in with Face ID" : "Sign in with Touch ID")
                            }
                            .frame(maxWidth: .infinity)
                            .padding()
                            .background(Color.accentColor)
                            .foregroundColor(.white)
                            .cornerRadius(10)
                        }
                    }
                    
                    // Sign In/Sign Up Picker
                    Picker("Authentication Mode", selection: $viewModel.isSignIn) {
                        Text("Sign In").tag(true)
                        Text("Create Account").tag(false)
                    }
                    .pickerStyle(SegmentedPickerStyle())
                    
                    // Form Fields
                    VStack(spacing: 16) {
                        if !viewModel.isSignIn {
                            CustomTextField(
                                text: $viewModel.name,
                                placeholder: "Full Name",
                                systemImage: "person.fill"
                            )
                        }
                        
                        CustomTextField(
                            text: $viewModel.email,
                            placeholder: "Email",
                            systemImage: "envelope.fill",
                            keyboardType: .emailAddress
                        )
                        
                        CustomSecureField(
                            text: $viewModel.password,
                            placeholder: "Password",
                            systemImage: "lock.fill"
                        )
                    }
                    
                    // Sign In/Sign Up Button
                    Button(action: viewModel.handleAuthentication) {
                        if viewModel.isLoading {
                            ProgressView()
                                .progressViewStyle(CircularProgressViewStyle(tint: .white))
                        } else {
                            Text(viewModel.isSignIn ? "Sign In" : "Create Account")
                        }
                    }
                    .frame(maxWidth: .infinity)
                    .padding()
                    .background(Color.accentColor)
                    .foregroundColor(.white)
                    .cornerRadius(10)
                    .disabled(viewModel.isLoading)
                    
                    // Social Sign In Options
                    VStack(spacing: 16) {
                        Text("Or continue with")
                            .foregroundColor(.secondary)
                        
                        HStack(spacing: 16) {
                            // Google Sign In
                            Button(action: viewModel.signInWithGoogle) {
                                HStack {
                                    Image("google_logo")
                                        .resizable()
                                        .aspectRatio(contentMode: .fit)
                                        .frame(width: 20, height: 20)
                                    Text("Google")
                                }
                                .frame(maxWidth: .infinity)
                                .padding()
                                .background(Color(.systemBackground))
                                .cornerRadius(10)
                                .overlay(
                                    RoundedRectangle(cornerRadius: 10)
                                        .stroke(Color.secondary.opacity(0.3), lineWidth: 1)
                                )
                            }
                            
                            // Apple Sign In
                            SignInWithAppleButton { request in
                                request.requestedScopes = [.fullName, .email]
                            } onCompletion: { result in
                                viewModel.handleAppleSignIn(result)
                            }
                            .signInWithAppleButtonStyle(
                                colorScheme == .dark ? .white : .black
                            )
                            .frame(height: 50)
                            .cornerRadius(10)
                        }
                    }
                    
                    // Security Notice
                    HStack(spacing: 16) {
                        Image(systemName: "lock.shield.fill")
                            .foregroundColor(.accentColor)
                        
                        VStack(alignment: .leading, spacing: 4) {
                            Text("Secure Authentication")
                                .font(.headline)
                            Text("Your data is protected with industry-standard encryption")
                                .font(.subheadline)
                                .foregroundColor(.secondary)
                        }
                    }
                    .padding()
                    .background(Color(.systemGray6))
                    .cornerRadius(10)
                }
                .padding()
            }
            .navigationBarHidden(true)
            .alert(isPresented: $viewModel.showError) {
                Alert(
                    title: Text("Error"),
                    message: Text(viewModel.errorMessage),
                    dismissButton: .default(Text("OK"))
                )
            }
        }
    }
}

struct CustomTextField: View {
    let text: Binding<String>
    let placeholder: String
    let systemImage: String
    var keyboardType: UIKeyboardType = .default
    
    var body: some View {
        HStack {
            Image(systemName: systemImage)
                .foregroundColor(.secondary)
            TextField(placeholder, text: text)
                .keyboardType(keyboardType)
                .autocapitalization(.none)
        }
        .padding()
        .background(Color(.systemGray6))
        .cornerRadius(10)
    }
}

struct CustomSecureField: View {
    @State private var isSecure = true
    let text: Binding<String>
    let placeholder: String
    let systemImage: String
    
    var body: some View {
        HStack {
            Image(systemName: systemImage)
                .foregroundColor(.secondary)
            
            if isSecure {
                SecureField(placeholder, text: text)
            } else {
                TextField(placeholder, text: text)
            }
            
            Button(action: { isSecure.toggle() }) {
                Image(systemName: isSecure ? "eye.slash.fill" : "eye.fill")
                    .foregroundColor(.secondary)
            }
        }
        .padding()
        .background(Color(.systemGray6))
        .cornerRadius(10)
    }
}

class AuthenticationViewModel: ObservableObject {
    @Published var isSignIn = true
    @Published var name = ""
    @Published var email = ""
    @Published var password = ""
    @Published var isLoading = false
    @Published var showError = false
    @Published var errorMessage = ""
    @Published var biometricType: BiometricType = .none
    
    private let context = LAContext()
    
    init() {
        checkBiometricAvailability()
    }
    
    private func checkBiometricAvailability() {
        var error: NSError?
        if context.canEvaluatePolicy(.deviceOwnerAuthenticationWithBiometrics, error: &error) {
            biometricType = context.biometryType == .faceID ? .faceID : .touchID
        } else {
            biometricType = .none
        }
    }
    
    func authenticateWithBiometrics() {
        isLoading = true
        let reason = "Log in to your account"
        
        context.evaluatePolicy(.deviceOwnerAuthenticationWithBiometrics, localizedReason: reason) { success, error in
            DispatchQueue.main.async {
                self.isLoading = false
                if success {
                    // Handle successful authentication
                    print("Biometric authentication successful")
                } else {
                    self.showError = true
                    self.errorMessage = error?.localizedDescription ?? "Authentication failed"
                }
            }
        }
    }
    
    func handleAuthentication() {
        guard validateFields() else { return }
        
        isLoading = true
        // Simulate network request
        DispatchQueue.main.asyncAfter(deadline: .now() + 1.5) {
            self.isLoading = false
            // Handle authentication success
            print("Authentication successful")
        }
    }
    
    func signInWithGoogle() {
        isLoading = true
        // Implement Google Sign In
        GIDSignIn.sharedInstance.signIn(withPresenting: UIApplication.shared.windows.first?.rootViewController ?? UIViewController()) { signInResult, error in
            DispatchQueue.main.async {
                self.isLoading = false
                if let error = error {
                    self.showError = true
                    self.errorMessage = error.localizedDescription
                } else if let user = signInResult?.user {
                    // Handle successful Google sign in
                    print("Google sign in successful: \(user.profile?.email ?? "")")
                }
            }
        }
    }
    
    func handleAppleSignIn(_ result: Result<ASAuthorization, Error>) {
        DispatchQueue.main.async {
            switch result {
            case .success(let authorization):
                if let appleIDCredential = authorization.credential as? ASAuthorizationAppleIDCredential {
                    // Handle successful Apple sign in
                    print("Apple sign in successful: \(appleIDCredential.email ?? "")")
                }
            case .failure(let error):
                self.showError = true
                self.errorMessage = error.localizedDescription
            }
        }
    }
    
    private func validateFields() -> Bool {
        if !isSignIn && name.isEmpty {
            showError = true
            errorMessage = "Please enter your name"
            return false
        }
        
        if email.isEmpty {
            showError = true
            errorMessage = "Please enter your email"
            return false
        }
        
        if !email.contains("@") {
            showError = true
            errorMessage = "Please enter a valid email"
            return false
        }
        
        if password.isEmpty {
            showError = true
            errorMessage = "Please enter your password"
            return false
        }
        
        if password.count < 8 {
            showError = true
            errorMessage = "Password must be at least 8 characters"
            return false
        }
        
        return true
    }
}

enum BiometricType {
    case none
    case touchID
    case faceID
}

struct AuthenticationView_Previews: PreviewProvider {
    static var previews: some View {
        AuthenticationView()
    }
} 