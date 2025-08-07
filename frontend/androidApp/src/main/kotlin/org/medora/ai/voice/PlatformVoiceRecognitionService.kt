package org.medoli.ai.voice

import android.content.Context
import android.content.Intent
import android.os.Bundle
import android.speech.RecognitionListener
import android.speech.RecognizerIntent
import android.speech.SpeechRecognizer
import kotlinx.coroutines.channels.awaitClose
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.callbackFlow
import java.util.*

actual class PlatformVoiceRecognitionService : VoiceRecognitionService {
    private var speechRecognizer: SpeechRecognizer? = null
    private var isListening = false
    private var context: Context? = null
    
    fun setContext(ctx: Context) {
        context = ctx
    }
    
    override suspend fun startListening(language: String): Flow<VoiceRecognitionResult> = callbackFlow {
        val ctx = context ?: run {
            trySend(VoiceRecognitionResult.Error("Context not available", -1))
            close()
            return@callbackFlow
        }
        
        if (!isAvailable()) {
            trySend(VoiceRecognitionResult.Error("Speech recognition not available", -1))
            close()
            return@callbackFlow
        }
        
        speechRecognizer = SpeechRecognizer.createSpeechRecognizer(ctx)
        
        val intent = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).apply {
            putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
            putExtra(RecognizerIntent.EXTRA_LANGUAGE, language)
            putExtra(RecognizerIntent.EXTRA_PROMPT, "Speak your symptoms...")
        }
        
        speechRecognizer?.setRecognitionListener(object : RecognitionListener {
            override fun onReadyForSpeech(params: Bundle?) {
                isListening = true
                trySend(VoiceRecognitionResult.Listening)
            }
            
            override fun onBeginningOfSpeech() {}
            override fun onRmsChanged(rmsdB: Float) {}
            override fun onBufferReceived(buffer: ByteArray?) {}
            
            override fun onEndOfSpeech() {
                isListening = false
            }
            
            override fun onError(error: Int) {
                isListening = false
                val errorMessage = when (error) {
                    SpeechRecognizer.ERROR_NO_MATCH -> "No speech detected"
                    SpeechRecognizer.ERROR_SPEECH_TIMEOUT -> "Speech timeout"
                    SpeechRecognizer.ERROR_NETWORK -> "Network error"
                    SpeechRecognizer.ERROR_NETWORK_TIMEOUT -> "Network timeout"
                    else -> "Voice recognition error"
                }
                trySend(VoiceRecognitionResult.Error(errorMessage, error))
            }
            
            override fun onResults(results: Bundle?) {
                isListening = false
                val matches = results?.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION)
                if (!matches.isNullOrEmpty()) {
                    val recognizedText = matches[0]
                    val confidence = results.getFloatArray(SpeechRecognizer.CONFIDENCE_SCORES)?.firstOrNull() ?: 0.8f
                    trySend(VoiceRecognitionResult.Success(recognizedText, confidence))
                } else {
                    trySend(VoiceRecognitionResult.Error("No results", -1))
                }
            }
            
            override fun onPartialResults(partialResults: Bundle?) {}
            override fun onEvent(eventType: Int, params: Bundle?) {}
        })
        
        speechRecognizer?.startListening(intent)
        
        awaitClose {
            speechRecognizer?.destroy()
            speechRecognizer = null
            isListening = false
        }
    }
    
    override suspend fun stopListening() {
        speechRecognizer?.stopListening()
        isListening = false
    }
    
    override fun isAvailable(): Boolean {
        val ctx = context ?: return false
        return SpeechRecognizer.isRecognitionAvailable(ctx)
    }
    
    override fun isListening(): Boolean = isListening
} 