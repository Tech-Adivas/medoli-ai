package org.medora.ai.voice

import kotlinx.coroutines.flow.Flow

interface VoiceService {
    suspend fun startSpeechRecognition(language: String): Flow<String>
    suspend fun stopSpeechRecognition()
    suspend fun speak(text: String, language: String)
    suspend fun stopSpeaking()
    fun isSupported(): Boolean
}

expect class PlatformVoiceService() : VoiceService 