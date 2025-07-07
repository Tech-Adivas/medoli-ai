package com.medora.ai.services

import android.content.Context
import android.speech.RecognitionListener
import android.speech.SpeechRecognizer
import android.speech.RecognizerIntent
import android.content.Intent
import kotlinx.coroutines.suspendCancellableCoroutine
import kotlin.coroutines.resume
import kotlin.coroutines.resumeWithException

class VoiceService {
    private var speechRecognizer: SpeechRecognizer? = null
    private var isRecording = false
    
    suspend fun startRecording(language: String): String = suspendCancellableCoroutine { continuation ->
        if (isRecording) {
            continuation.resume("")
            return@suspendCancellableCoroutine
        }
        
        isRecording = true
        
        val recognitionListener = object : RecognitionListener {
            override fun onReadyForSpeech(params: android.os.Bundle?) {}
            override fun onBeginningOfSpeech() {}
            override fun onRmsChanged(rmsdB: Float) {}
            override fun onBufferReceived(buffer: ByteArray?) {}
            override fun onEndOfSpeech() {
                isRecording = false
            }
            
            override fun onError(error: Int) {
                isRecording = false
                continuation.resumeWithException(Exception("Speech recognition error: $error"))
            }
            
            override fun onResults(results: android.os.Bundle?) {
                isRecording = false
                val matches = results?.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION)
                val transcription = matches?.firstOrNull() ?: ""
                continuation.resume(transcription)
            }
            
            override fun onPartialResults(partialResults: android.os.Bundle?) {}
            override fun onEvent(eventType: Int, params: android.os.Bundle?) {}
        }
        
        try {
            val intent = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).apply {
                putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
                putExtra(RecognizerIntent.EXTRA_LANGUAGE, getLanguageCode(language))
                putExtra(RecognizerIntent.EXTRA_MAX_RESULTS, 1)
            }
            
            speechRecognizer?.setRecognitionListener(recognitionListener)
            speechRecognizer?.startListening(intent)
            
        } catch (e: Exception) {
            isRecording = false
            continuation.resumeWithException(e)
        }
        
        continuation.invokeOnCancellation {
            stopRecording()
        }
    }
    
    fun stopRecording() {
        speechRecognizer?.stopListening()
        isRecording = false
    }
    
    private fun getLanguageCode(language: String): String {
        return when (language) {
            "hi" -> "hi-IN"
            "ta" -> "ta-IN"
            "te" -> "te-IN"
            "bn" -> "bn-IN"
            "mr" -> "mr-IN"
            "gu" -> "gu-IN"
            "kn" -> "kn-IN"
            "ml" -> "ml-IN"
            "pa" -> "pa-IN"
            "or" -> "or-IN"
            "as" -> "as-IN"
            else -> "en-US"
        }
    }
    
    fun isRecording(): Boolean = isRecording
}
