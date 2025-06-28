package org.medora.ai.viewmodel

import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import org.medora.ai.model.*
import org.medora.ai.network.ApiService
import kotlinx.datetime.Clock

class MainViewModel {
    private val apiService = ApiService()
    private val coroutineScope = CoroutineScope(Dispatchers.Main)
    
    // State flows
    private val _messages = MutableStateFlow<List<ChatMessage>>(emptyList())
    val messages: StateFlow<List<ChatMessage>> = _messages.asStateFlow()
    
    private val _isLoading = MutableStateFlow(false)
    val isLoading: StateFlow<Boolean> = _isLoading.asStateFlow()
    
    private val _currentUser = MutableStateFlow<User?>(null)
    val currentUser: StateFlow<User?> = _currentUser.asStateFlow()
    
    private val _selectedLanguage = MutableStateFlow("en")
    val selectedLanguage: StateFlow<String> = _selectedLanguage.asStateFlow()
    
    private val _medicalAnalyses = MutableStateFlow<List<MedicalAnalysis>>(emptyList())
    val medicalAnalyses: StateFlow<List<MedicalAnalysis>> = _medicalAnalyses.asStateFlow()
    
    private val _symptomAnalyses = MutableStateFlow<List<SymptomAnalysis>>(emptyList())
    val symptomAnalyses: StateFlow<List<SymptomAnalysis>> = _symptomAnalyses.asStateFlow()
    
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
        
        // Send to API
        coroutineScope.launch {
            try {
                _isLoading.value = true
                val response = apiService.sendMessage(text, language)
                _messages.value = _messages.value + response
            } catch (e: Exception) {
                // Handle error - add error message
                val errorMessage = ChatMessage(
                    id = generateId(),
                    text = "Sorry, I couldn't process your message. Please try again.",
                    isUser = false,
                    timestamp = Clock.System.now(),
                    language = language
                )
                _messages.value = _messages.value + errorMessage
            } finally {
                _isLoading.value = false
            }
        }
    }
    
    fun analyzeMedicalImage(imageData: String, imageType: String) {
        coroutineScope.launch {
            try {
                _isLoading.value = true
                val analysis = apiService.analyzeMedicalImage(imageData, imageType)
                _medicalAnalyses.value = _medicalAnalyses.value + analysis
            } catch (e: Exception) {
                // Handle error
            } finally {
                _isLoading.value = false
            }
        }
    }
    
    fun analyzeSymptoms(symptoms: List<String>, language: String = selectedLanguage.value) {
        coroutineScope.launch {
            try {
                _isLoading.value = true
                val analysis = apiService.analyzeSymptoms(symptoms, language)
                _symptomAnalyses.value = _symptomAnalyses.value + analysis
            } catch (e: Exception) {
                // Handle error
            } finally {
                _isLoading.value = false
            }
        }
    }
    
    fun login(email: String, password: String) {
        coroutineScope.launch {
            try {
                _isLoading.value = true
                val response = apiService.login(email, password)
                _currentUser.value = response.user
                // Store token securely (platform-specific)
            } catch (e: Exception) {
                // Handle error
            } finally {
                _isLoading.value = false
            }
        }
    }
    
    fun register(userData: RegisterRequest) {
        coroutineScope.launch {
            try {
                _isLoading.value = true
                val response = apiService.register(userData)
                _currentUser.value = response.user
                // Store token securely (platform-specific)
            } catch (e: Exception) {
                // Handle error
            } finally {
                _isLoading.value = false
            }
        }
    }
    
    fun setLanguage(language: String) {
        _selectedLanguage.value = language
    }
    
    fun clearMessages() {
        _messages.value = emptyList()
    }
    
    private fun generateId(): String = System.currentTimeMillis().toString()
} 