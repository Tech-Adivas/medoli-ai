package org.medora.ai.viewmodel

import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import org.medora.ai.model.*
import org.medora.ai.network.RetryApiService
import kotlinx.datetime.Clock

sealed class NetworkState {
    object Idle : NetworkState()
    object Loading : NetworkState()
    object Success : NetworkState()
    data class Error(val message: String, val isRetryable: Boolean = true, val errorType: ErrorType = ErrorType.UnknownError) : NetworkState()
}

sealed class ErrorType {
    object NetworkError : ErrorType()
    object ServerError : ErrorType()
    object AuthenticationError : ErrorType()
    object ValidationError : ErrorType()
    object UnknownError : ErrorType()
}

data class RetryState(
    val retryCount: Int = 0,
    val maxRetries: Int = 3,
    val lastFailedOperation: (() -> Unit)? = null
)

class EnhancedMainViewModel {
    private val apiService = RetryApiService()
    private val coroutineScope = CoroutineScope(Dispatchers.Main)
    
    // State flows
    private val _messages = MutableStateFlow<List<ChatMessage>>(emptyList())
    val messages: StateFlow<List<ChatMessage>> = _messages.asStateFlow()
    
    private val _networkState = MutableStateFlow<NetworkState>(NetworkState.Idle)
    val networkState: StateFlow<NetworkState> = _networkState.asStateFlow()
    
    private val _currentUser = MutableStateFlow<User?>(null)
    val currentUser: StateFlow<User?> = _currentUser.asStateFlow()
    
    private val _selectedLanguage = MutableStateFlow("en")
    val selectedLanguage: StateFlow<String> = _selectedLanguage.asStateFlow()
    
    private val _medicalAnalyses = MutableStateFlow<List<MedicalAnalysis>>(emptyList())
    val medicalAnalyses: StateFlow<List<MedicalAnalysis>> = _medicalAnalyses.asStateFlow()
    
    private val _symptomAnalyses = MutableStateFlow<List<SymptomAnalysis>>(emptyList())
    val symptomAnalyses: StateFlow<List<SymptomAnalysis>> = _symptomAnalyses.asStateFlow()
    
    // Retry state
    private val _retryState = MutableStateFlow(RetryState())
    val retryState: StateFlow<RetryState> = _retryState.asStateFlow()
    
    // Actions
    fun sendMessage(text: String, language: String = selectedLanguage.value) {
        if (text.isBlank()) return
        
        val userMessage = ChatMessage(
            id = generateId(),
            text = text,
            isUser = true,
            timestamp = Clock.System.now(),
            language = language
        )
        
        // Add user message immediately
        _messages.value = _messages.value + userMessage
        
        // Send to API with retry mechanism
        performWithRetry {
            apiService.sendMessage(text, language)
        } onSuccess { response ->
            _messages.value = _messages.value + response
            _networkState.value = NetworkState.Success
            resetRetryState()
        } onError { error ->
            handleError(error, "Failed to send message") {
                sendMessage(text, language)
            }
        }
    }
    
    fun analyzeMedicalImage(imageData: String, imageType: String) {
        performWithRetry {
            apiService.analyzeMedicalImage(imageData, imageType)
        } onSuccess { analysis ->
            _medicalAnalyses.value = _medicalAnalyses.value + analysis
            _networkState.value = NetworkState.Success
            resetRetryState()
        } onError { error ->
            handleError(error, "Failed to analyze medical image") {
                analyzeMedicalImage(imageData, imageType)
            }
        }
    }
    
    fun analyzeSymptoms(symptoms: List<String>, language: String = selectedLanguage.value) {
        performWithRetry {
            apiService.analyzeSymptoms(symptoms, language)
        } onSuccess { analysis ->
            _symptomAnalyses.value = _symptomAnalyses.value + analysis
            _networkState.value = NetworkState.Success
            resetRetryState()
        } onError { error ->
            handleError(error, "Failed to analyze symptoms") {
                analyzeSymptoms(symptoms, language)
            }
        }
    }
    
    fun login(email: String, password: String) {
        performWithRetry {
            apiService.login(email, password)
        } onSuccess { response ->
            _currentUser.value = response.user
            _networkState.value = NetworkState.Success
            resetRetryState()
            // Store token securely (platform-specific)
        } onError { error ->
            handleError(error, "Login failed") {
                login(email, password)
            }
        }
    }
    
    fun register(userData: RegisterRequest) {
        performWithRetry {
            apiService.register(userData)
        } onSuccess { response ->
            _currentUser.value = response.user
            _networkState.value = NetworkState.Success
            resetRetryState()
            // Store token securely (platform-specific)
        } onError { error ->
            handleError(error, "Registration failed") {
                register(userData)
            }
        }
    }
    
    fun retryLastOperation() {
        _retryState.value.lastFailedOperation?.invoke()
        resetRetryState()
    }
    
    fun setLanguage(language: String) {
        _selectedLanguage.value = language
    }
    
    fun clearMessages() {
        _messages.value = emptyList()
    }
    
    fun clearError() {
        _networkState.value = NetworkState.Idle
        resetRetryState()
    }
    
    private fun resetRetryState() {
        _retryState.value = RetryState()
    }
    
    private fun <T> performWithRetry(
        operation: suspend () -> Result<T>,
        onSuccess: (T) -> Unit = {},
        onError: (Exception) -> Unit = {}
    ) {
        coroutineScope.launch {
            _networkState.value = NetworkState.Loading
            
            val result = operation()
            result.fold(
                onSuccess = { 
                    onSuccess(it)
                },
                onFailure = { exception ->
                    onError(exception)
                }
            )
        }
    }
    
    private fun handleError(exception: Exception, defaultMessage: String, retryOperation: () -> Unit) {
        val (errorMessage, errorType, isRetryable) = when (exception) {
            is io.ktor.client.plugins.HttpRequestTimeoutException -> 
                Triple("Request timed out. Please check your connection.", ErrorType.NetworkError, true)
            
            is io.ktor.client.plugins.HttpServerErrorException -> 
                Triple("Server error. Please try again later.", ErrorType.ServerError, true)
            
            is io.ktor.client.plugins.HttpClientErrorException -> {
                when (exception.response.status.value) {
                    401 -> Triple("Authentication failed. Please login again.", ErrorType.AuthenticationError, false)
                    403 -> Triple("Access denied. You don't have permission for this action.", ErrorType.AuthenticationError, false)
                    404 -> Triple("Resource not found.", ErrorType.ValidationError, false)
                    429 -> Triple("Too many requests. Please wait a moment.", ErrorType.NetworkError, true)
                    422 -> Triple("Invalid data provided.", ErrorType.ValidationError, false)
                    else -> Triple("Client error: ${exception.response.status.value}", ErrorType.ValidationError, false)
                }
            }
            else -> {
                val isNetworkError = exception.message?.contains("timeout", ignoreCase = true) == true ||
                        exception.message?.contains("connection", ignoreCase = true) == true
                Triple(exception.message ?: defaultMessage, 
                       if (isNetworkError) ErrorType.NetworkError else ErrorType.UnknownError, 
                       isNetworkError)
            }
        }
        
        _networkState.value = NetworkState.Error(errorMessage, isRetryable, errorType)
        
        if (isRetryable && _retryState.value.retryCount < _retryState.value.maxRetries) {
            _retryState.value = _retryState.value.copy(
                retryCount = _retryState.value.retryCount + 1,
                lastFailedOperation = retryOperation
            )
        } else {
            _retryState.value = _retryState.value.copy(
                lastFailedOperation = retryOperation
            )
        }
    }
    
    private fun generateId(): String = System.currentTimeMillis().toString()
} 