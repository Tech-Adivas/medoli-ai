package org.medoli.ai.voice

import kotlinx.coroutines.flow.Flow

interface VoiceRecognitionService {
    suspend fun startListening(language: String = "en"): Flow<VoiceRecognitionResult>
    suspend fun stopListening()
    fun isAvailable(): Boolean
    fun isListening(): Boolean
}

sealed class VoiceRecognitionResult {
    data class Success(val text: String, val confidence: Float) : VoiceRecognitionResult()
    data class Error(val message: String, val errorCode: Int) : VoiceRecognitionResult()
    object Listening : VoiceRecognitionResult()
    object Stopped : VoiceRecognitionResult()
}

expect class PlatformVoiceRecognitionService() : VoiceRecognitionService 