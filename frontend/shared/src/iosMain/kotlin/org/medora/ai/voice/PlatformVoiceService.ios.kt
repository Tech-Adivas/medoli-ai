package org.medora.ai.voice

import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.flow
import platform.AVFoundation.*
import platform.Speech.*
import platform.Foundation.*

actual class PlatformVoiceService : VoiceService {
    private var speechRecognizer: SFSpeechRecognizer? = null
    private var audioEngine: AVAudioEngine? = null
    private var recognitionRequest: SFSpeechAudioBufferRecognitionRequest? = null
    private var recognitionTask: SFSpeechRecognitionTask? = null
    private var synthesizer: AVSpeechSynthesizer? = null
    
    init {
        speechRecognizer = SFSpeechRecognizer()
        audioEngine = AVAudioEngine()
        synthesizer = AVSpeechSynthesizer()
    }
    
    override suspend fun startSpeechRecognition(language: String): Flow<String> = flow {
        val recognizer = speechRecognizer ?: return@flow
        val engine = audioEngine ?: return@flow
        
        // Request authorization
        SFSpeechRecognizer.requestAuthorization { status ->
            if (status == SFSpeechRecognizerAuthorizationStatusAuthorized) {
                // Start recognition
                startRecognition(engine, recognizer, language) { text ->
                    trySend(text)
                }
            }
        }
    }
    
    private fun startRecognition(
        engine: AVAudioEngine,
        recognizer: SFSpeechRecognizer,
        language: String,
        onResult: (String) -> Unit
    ) {
        val inputNode = engine.inputNode
        
        recognitionRequest = SFSpeechAudioBufferRecognitionRequest().apply {
            shouldReportPartialResults = true
        }
        
        recognitionTask = recognizer.recognitionTaskWithRequest(recognitionRequest!!) { result, error ->
            if (result != null) {
                val transcript = result.bestTranscription.formattedString
                onResult(transcript)
            }
        }
        
        val recordingFormat = inputNode.outputFormatForBus(0)
        inputNode.installTapOnBus(0, bufferSize = 1024, format = recordingFormat) { buffer, _ ->
            recognitionRequest?.appendAudioPCMBuffer(buffer)
        }
        
        engine.prepare()
        engine.startAndReturnError(null)
    }
    
    override suspend fun stopSpeechRecognition() {
        audioEngine?.stop()
        audioEngine?.inputNode?.removeTapOnBus(0)
        recognitionRequest?.endAudio()
        recognitionTask?.cancel()
    }
    
    override suspend fun speak(text: String, language: String) {
        val utterance = AVSpeechUtterance.speechUtteranceWithString(text)
        utterance.voice = AVSpeechSynthesisVoice.voiceWithLanguage(language)
        utterance.rate = 0.5f
        utterance.pitchMultiplier = 1.0f
        utterance.volume = 1.0f
        
        synthesizer?.stopSpeakingAtBoundary(AVSpeechBoundaryImmediate)
        synthesizer?.speakUtterance(utterance)
    }
    
    override suspend fun stopSpeaking() {
        synthesizer?.stopSpeakingAtBoundary(AVSpeechBoundaryImmediate)
    }
    
    override fun isSupported(): Boolean {
        return speechRecognizer != null && audioEngine != null && synthesizer != null
    }
} 