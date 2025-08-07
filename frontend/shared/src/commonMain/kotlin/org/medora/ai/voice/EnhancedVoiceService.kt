package org.medoli.ai.voice

import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import org.medoli.ai.voice.VoiceRecognitionResult

interface EnhancedVoiceService {
    suspend fun startRealTimeConversation(language: String = "en"): Flow<RealTimeVoiceResult>
    suspend fun stopRealTimeConversation()
    suspend fun processVoiceInput(audioData: ByteArray): Flow<VoiceProcessingResult>
    fun isRealTimeMode(): Boolean
    fun getVoiceQuality(): VoiceQuality
    fun setVoiceQuality(quality: VoiceQuality)
}

sealed class RealTimeVoiceResult {
    data class SpeechDetected(val confidence: Float) : RealTimeVoiceResult()
    data class PartialText(val text: String, val confidence: Float) : RealTimeVoiceResult()
    data class FinalText(val text: String, val confidence: Float) : RealTimeVoiceResult()
    data class Error(val message: String, val errorCode: Int) : RealTimeVoiceResult()
    object Listening : RealTimeVoiceResult()
    object Stopped : RealTimeVoiceResult()
}

sealed class VoiceProcessingResult {
    data class Success(val text: String, val confidence: Float, val language: String) : VoiceProcessingResult()
    data class Error(val message: String, val errorCode: Int) : VoiceProcessingResult()
    object Processing : VoiceProcessingResult()
}

enum class VoiceQuality {
    LOW, MEDIUM, HIGH, ULTRA
}

class EnhancedVoiceServiceImpl : EnhancedVoiceService {
    private val voiceRecognitionService = PlatformVoiceRecognitionService()
    private val _isRealTimeMode = MutableStateFlow(false)
    private val _voiceQuality = MutableStateFlow(VoiceQuality.HIGH)
    
    override suspend fun startRealTimeConversation(language: String): Flow<RealTimeVoiceResult> {
        _isRealTimeMode.value = true
        return voiceRecognitionService.startListening(language).mapToRealTimeResult()
    }
    
    override suspend fun stopRealTimeConversation() {
        voiceRecognitionService.stopListening()
        _isRealTimeMode.value = false
    }
    
    override suspend fun processVoiceInput(audioData: ByteArray): Flow<VoiceProcessingResult> {
        // TODO: Implement audio processing with the specified quality
        return kotlinx.coroutines.flow.flow {
            emit(VoiceProcessingResult.Processing)
            // Simulate processing
            kotlinx.coroutines.delay(1000)
            emit(VoiceProcessingResult.Success("Processed audio input", 0.9f, "en"))
        }
    }
    
    override fun isRealTimeMode(): Boolean = _isRealTimeMode.value
    
    override fun getVoiceQuality(): VoiceQuality = _voiceQuality.value
    
    override fun setVoiceQuality(quality: VoiceQuality) {
        _voiceQuality.value = quality
    }
}

private fun Flow<VoiceRecognitionResult>.mapToRealTimeResult(): Flow<RealTimeVoiceResult> {
    return kotlinx.coroutines.flow.map { result ->
        when (result) {
            is VoiceRecognitionResult.Listening -> RealTimeVoiceResult.Listening
            is VoiceRecognitionResult.Success -> RealTimeVoiceResult.FinalText(result.text, result.confidence)
            is VoiceRecognitionResult.Error -> RealTimeVoiceResult.Error(result.message, result.errorCode)
            is VoiceRecognitionResult.Stopped -> RealTimeVoiceResult.Stopped
        }
    }
} 