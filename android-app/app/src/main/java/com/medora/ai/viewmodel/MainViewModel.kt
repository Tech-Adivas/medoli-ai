package com.medora.ai.viewmodel

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.getValue
import androidx.compose.runtime.setValue
import kotlinx.coroutines.launch
import kotlinx.coroutines.delay
import com.medora.ai.model.ChatMessage
import com.medora.ai.model.HealthMetric
import com.medora.ai.model.MedicalAnalysis
import com.medora.ai.services.ApiService
import com.medora.ai.services.VoiceService
import java.util.*

class MainViewModel : ViewModel() {
    private val apiService = ApiService()
    private val voiceService = VoiceService()
    
    val messages = mutableStateListOf<ChatMessage>()
    var isLoading by mutableStateOf(false)
    var currentUser by mutableStateOf<String?>(null)
    var selectedLanguage by mutableStateOf("en")
    
    val healthMetrics = mutableStateListOf<HealthMetric>()
    val medicalAnalyses = mutableStateListOf<MedicalAnalysis>()
    
    var isVoiceRecording by mutableStateOf(false)
    var voiceTranscription by mutableStateOf("")
    
    init {
        loadInitialData()
    }
    
    private fun loadInitialData() {
        viewModelScope.launch {
            loadHealthMetrics()
            loadRecentAnalyses()
        }
    }
    
    fun sendMessage(message: String, language: String) {
        if (message.isBlank()) return
        
        val userMessage = ChatMessage(
            id = UUID.randomUUID().toString(),
            text = message,
            isFromUser = true,
            timestamp = System.currentTimeMillis(),
            language = language
        )
        
        messages.add(userMessage)
        
        viewModelScope.launch {
            isLoading = true
            try {
                val response = apiService.sendChatMessage(message, language)
                
                val aiMessage = ChatMessage(
                    id = UUID.randomUUID().toString(),
                    text = response.response,
                    isFromUser = false,
                    timestamp = System.currentTimeMillis(),
                    language = language,
                    confidence = response.confidence
                )
                
                messages.add(aiMessage)
                
            } catch (e: Exception) {
                val errorMessage = ChatMessage(
                    id = UUID.randomUUID().toString(),
                    text = "Sorry, I couldn't process your message. Please try again.",
                    isFromUser = false,
                    timestamp = System.currentTimeMillis(),
                    language = language,
                    isError = true
                )
                messages.add(errorMessage)
            } finally {
                isLoading = false
            }
        }
    }
    
    fun startVoiceRecording(language: String) {
        isVoiceRecording = true
        viewModelScope.launch {
            try {
                val transcription = voiceService.startRecording(language)
                voiceTranscription = transcription
                if (transcription.isNotEmpty()) {
                    sendMessage(transcription, language)
                }
            } catch (e: Exception) {
                voiceTranscription = "Voice recognition failed"
            } finally {
                isVoiceRecording = false
            }
        }
    }
    
    fun stopVoiceRecording() {
        isVoiceRecording = false
        voiceService.stopRecording()
    }
    
    fun analyzeMedicalImage(imageUri: String, analysisType: String) {
        viewModelScope.launch {
            isLoading = true
            try {
                val analysis = apiService.analyzeMedicalImage(imageUri, analysisType)
                
                val medicalAnalysis = MedicalAnalysis(
                    id = UUID.randomUUID().toString(),
                    type = analysisType,
                    result = analysis.analysis,
                    confidence = analysis.confidence,
                    severity = analysis.severity,
                    recommendations = analysis.recommendations,
                    timestamp = System.currentTimeMillis()
                )
                
                medicalAnalyses.add(0, medicalAnalysis)
                
            } catch (e: Exception) {
                // Handle error
            } finally {
                isLoading = false
            }
        }
    }
    
    private suspend fun loadHealthMetrics() {
        try {
            val metrics = apiService.getHealthMetrics()
            healthMetrics.clear()
            healthMetrics.addAll(metrics)
        } catch (e: Exception) {
            // Handle error
        }
    }
    
    private suspend fun loadRecentAnalyses() {
        try {
            val analyses = apiService.getRecentAnalyses()
            medicalAnalyses.clear()
            medicalAnalyses.addAll(analyses)
        } catch (e: Exception) {
            // Handle error
        }
    }
    
    fun refreshData() {
        viewModelScope.launch {
            loadHealthMetrics()
            loadRecentAnalyses()
        }
    }
    
    fun clearMessages() {
        messages.clear()
    }
    
    fun setLanguage(language: String) {
        selectedLanguage = language
    }
    
    fun getEmergencyContacts() {
        viewModelScope.launch {
            try {
                val contacts = apiService.getEmergencyContacts()
                // Handle emergency contacts
            } catch (e: Exception) {
                // Handle error
            }
        }
    }
    
    fun getHealthTips(language: String) {
        viewModelScope.launch {
            try {
                val tips = apiService.getHealthTips(language)
                // Handle health tips
            } catch (e: Exception) {
                // Handle error
            }
        }
    }
}
