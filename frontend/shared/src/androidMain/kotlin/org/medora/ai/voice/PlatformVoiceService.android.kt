package org.medora.ai.voice

import android.content.Context
import android.speech.RecognitionListener
import android.speech.RecognizerIntent
import android.speech.SpeechRecognizer
import android.speech.tts.TextToSpeech
import kotlinx.coroutines.channels.awaitClose
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.callbackFlow
import java.util.*

actual class PlatformVoiceService : VoiceService {
    private var speechRecognizer: SpeechRecognizer? = null
    private var textToSpeech: TextToSpeech? = null
    private var context: Context? = null
    
    fun initialize(context: Context) {
        this.context = context
        speechRecognizer = SpeechRecognizer.createSpeechRecognizer(context)
        textToSpeech = TextToSpeech(context) { status ->
            if (status == TextToSpeech.SUCCESS) {
                textToSpeech?.language = Locale.US
                textToSpeech?.setSpeechRate(0.8f)
                textToSpeech?.setPitch(1.0f)
            }
        }
    }
    
    override suspend fun startSpeechRecognition(language: String): Flow<String> = callbackFlow {
        val recognizer = speechRecognizer ?: return@callbackFlow
        
        recognizer.setRecognitionListener(object : RecognitionListener {
            override fun onReadyForSpeech(params: Bundle?) {}
            override fun onBeginningOfSpeech() {}
            override fun onRmsChanged(rmsdB: Float) {}
            override fun onBufferReceived(buffer: ByteArray?) {}
            override fun onEndOfSpeech() {}
            override fun onError(error: Int) {}
            override fun onPartialResults(partialResults: Bundle?) {}
            override fun onEvent(eventType: Int, params: Bundle?) {}
            
            override fun onResults(results: Bundle?) {
                val matches = results?.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION)
                if (!matches.isNullOrEmpty()) {
                    trySend(matches[0])
                }
            }
        })
        
        val intent = android.content.Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).apply {
            putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
            putExtra(RecognizerIntent.EXTRA_LANGUAGE, language)
            putExtra(RecognizerIntent.EXTRA_PROMPT, "Speak now...")
        }
        
        recognizer.startListening(intent)
        
        awaitClose {
            recognizer.stopListening()
        }
    }
    
    override suspend fun stopSpeechRecognition() {
        speechRecognizer?.stopListening()
    }
    
    override suspend fun speak(text: String, language: String) {
        textToSpeech?.let { tts ->
            tts.stop()
            tts.speak(text, TextToSpeech.QUEUE_FLUSH, null, null)
        }
    }
    
    override suspend fun stopSpeaking() {
        textToSpeech?.stop()
    }
    
    override fun isSupported(): Boolean {
        return speechRecognizer != null && textToSpeech != null
    }
    
    fun destroy() {
        speechRecognizer?.destroy()
        textToSpeech?.shutdown()
    }
} 