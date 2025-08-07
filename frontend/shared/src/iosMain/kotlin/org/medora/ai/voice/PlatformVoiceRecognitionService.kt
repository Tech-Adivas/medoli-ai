package org.medoli.ai.voice

import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.flow
import platform.AVFoundation.*
import platform.Speech.*
import platform.Foundation.*

actual class PlatformVoiceRecognitionService : VoiceRecognitionService {
    private var speechRecognizer: SFSpeechRecognizer? = null
    private var recognitionTask: SFSpeechRecognitionTask? = null
    private var audioEngine: AVAudioEngine? = null
    private var isListening = false
    
    override suspend fun startListening(language: String): Flow<VoiceRecognitionResult> = flow {
        if (!isAvailable()) {
            emit(VoiceRecognitionResult.Error("Speech recognition not available", -1))
            return@flow
        }
        
        // Request authorization
        val authStatus = SFSpeechRecognizer.authorizationStatus()
        when (authStatus) {
            SFSpeechRecognizerAuthorizationStatusNotDetermined -> {
                SFSpeechRecognizer.requestAuthorization { status ->
                    if (status == SFSpeechRecognizerAuthorizationStatusAuthorized) {
                        startRecognition(language)
                    } else {
                        emit(VoiceRecognitionResult.Error("Speech recognition not authorized", -1))
                    }
                }
            }
            SFSpeechRecognizerAuthorizationStatusDenied, 
            SFSpeechRecognizerAuthorizationStatusRestricted -> {
                emit(VoiceRecognitionResult.Error("Speech recognition not authorized", -1))
            }
            SFSpeechRecognizerAuthorizationStatusAuthorized -> {
                startRecognition(language)
            }
        }
    }
    
    private suspend fun startRecognition(language: String) {
        try {
            // Initialize speech recognizer
            speechRecognizer = SFSpeechRecognizer(locale = NSLocale(localeIdentifier = language))
            
            // Initialize audio engine
            audioEngine = AVAudioEngine()
            val inputNode = audioEngine?.inputNode ?: run {
                emit(VoiceRecognitionResult.Error("Audio engine not available", -1))
                return
            }
            
            // Create recognition request
            val recognitionRequest = SFSpeechAudioBufferRecognitionRequest()
            recognitionRequest.shouldReportPartialResults = true
            
            // Start recognition task
            recognitionTask = speechRecognizer?.recognitionTaskWithRequest(
                recognitionRequest,
                resultHandler = { result, error ->
                    if (error != null) {
                        emit(VoiceRecognitionResult.Error(error.localizedDescription ?: "Unknown error", -1))
                        return@recognitionTaskWithRequest
                    }
                    
                    if (result?.isFinal == true) {
                        val recognizedText = result.bestTranscription.formattedString
                        val confidence = result.confidence.toFloat()
                        emit(VoiceRecognitionResult.Success(recognizedText, confidence))
                        stopListening()
                    } else {
                        emit(VoiceRecognitionResult.Listening)
                    }
                }
            )
            
            // Configure audio session
            val audioSession = AVAudioSession.sharedInstance()
            audioSession.setCategory(AVAudioSessionCategoryRecord, error = null)
            audioSession.setActive(true, error = null)
            
            // Install tap on input node
            val recordingFormat = inputNode.outputFormatForBus(0)
            inputNode.installTapOnBus(0, bufferSize = 1024, format = recordingFormat) { buffer, _ ->
                recognitionRequest.appendAudioPCMBuffer(buffer)
            }
            
            // Start audio engine
            audioEngine?.prepare()
            audioEngine?.startAndReturnError(null)
            
            isListening = true
            emit(VoiceRecognitionResult.Listening)
            
        } catch (e: Exception) {
            emit(VoiceRecognitionResult.Error(e.message ?: "Unknown error", -1))
        }
    }
    
    override suspend fun stopListening() {
        recognitionTask?.cancel()
        recognitionTask = null
        
        audioEngine?.stop()
        audioEngine?.inputNode?.removeTapOnBus(0)
        audioEngine = null
        
        speechRecognizer = null
        isListening = false
        
        emit(VoiceRecognitionResult.Stopped)
    }
    
    override fun isAvailable(): Boolean {
        return SFSpeechRecognizer.authorizationStatus() == SFSpeechRecognizerAuthorizationStatusAuthorized
    }
    
    override fun isListening(): Boolean = isListening
} 