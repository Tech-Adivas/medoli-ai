package org.medoli.ai.database

import kotlinx.coroutines.flow.Flow
import org.medoli.ai.model.ChatMessage
import org.medoli.ai.model.MedicalAnalysis
import org.medoli.ai.model.SymptomAnalysis
import org.medoli.ai.model.User
import kotlinx.datetime.Instant

interface DatabaseService {
    // Chat messages
    suspend fun saveMessage(message: ChatMessage)
    suspend fun getMessages(limit: Int = 100): List<ChatMessage>
    suspend fun deleteMessage(messageId: String)
    suspend fun clearMessages()
    
    // Medical analyses
    suspend fun saveMedicalAnalysis(analysis: MedicalAnalysis)
    suspend fun getMedicalAnalyses(): List<MedicalAnalysis>
    suspend fun deleteMedicalAnalysis(analysisId: String)
    
    // Symptom analyses
    suspend fun saveSymptomAnalysis(analysis: SymptomAnalysis)
    suspend fun getSymptomAnalyses(): List<SymptomAnalysis>
    suspend fun deleteSymptomAnalysis(analysisId: String)
    
    // User data
    suspend fun saveUser(user: User)
    suspend fun getUser(): User?
    suspend fun updateUser(user: User)
    suspend fun deleteUser()
    
    // Offline queue
    suspend fun addToOfflineQueue(action: OfflineAction)
    suspend fun getOfflineQueue(): List<OfflineAction>
    suspend fun removeFromOfflineQueue(actionId: String)
    suspend fun clearOfflineQueue()
    
    // Sync status
    suspend fun setLastSyncTime(timestamp: Instant)
    suspend fun getLastSyncTime(): Instant?
    suspend fun isOnline(): Boolean
}

sealed class OfflineAction {
    data class SendMessage(
        val id: String,
        val text: String,
        val language: String,
        val timestamp: Instant
    ) : OfflineAction()
    
    data class AnalyzeImage(
        val id: String,
        val imageData: String,
        val imageType: String,
        val timestamp: Instant
    ) : OfflineAction()
    
    data class AnalyzeSymptoms(
        val id: String,
        val symptoms: List<String>,
        val language: String,
        val timestamp: Instant
    ) : OfflineAction()
}

// In-memory implementation for now (can be replaced with SQLDelight or other database)
class InMemoryDatabaseService : DatabaseService {
    private val messages = mutableListOf<ChatMessage>()
    private val medicalAnalyses = mutableListOf<MedicalAnalysis>()
    private val symptomAnalyses = mutableListOf<SymptomAnalysis>()
    private var currentUser: User? = null
    private val offlineQueue = mutableListOf<OfflineAction>()
    private var lastSyncTime: Instant? = null
    private var isOnlineStatus = true
    
    override suspend fun saveMessage(message: ChatMessage) {
        messages.add(message)
    }
    
    override suspend fun getMessages(limit: Int): List<ChatMessage> {
        return messages.takeLast(limit)
    }
    
    override suspend fun deleteMessage(messageId: String) {
        messages.removeAll { it.id == messageId }
    }
    
    override suspend fun clearMessages() {
        messages.clear()
    }
    
    override suspend fun saveMedicalAnalysis(analysis: MedicalAnalysis) {
        medicalAnalyses.add(analysis)
    }
    
    override suspend fun getMedicalAnalyses(): List<MedicalAnalysis> {
        return medicalAnalyses.toList()
    }
    
    override suspend fun deleteMedicalAnalysis(analysisId: String) {
        medicalAnalyses.removeAll { it.id == analysisId }
    }
    
    override suspend fun saveSymptomAnalysis(analysis: SymptomAnalysis) {
        symptomAnalyses.add(analysis)
    }
    
    override suspend fun getSymptomAnalyses(): List<SymptomAnalysis> {
        return symptomAnalyses.toList()
    }
    
    override suspend fun deleteSymptomAnalysis(analysisId: String) {
        symptomAnalyses.removeAll { it.id == analysisId }
    }
    
    override suspend fun saveUser(user: User) {
        currentUser = user
    }
    
    override suspend fun getUser(): User? {
        return currentUser
    }
    
    override suspend fun updateUser(user: User) {
        currentUser = user
    }
    
    override suspend fun deleteUser() {
        currentUser = null
    }
    
    override suspend fun addToOfflineQueue(action: OfflineAction) {
        offlineQueue.add(action)
    }
    
    override suspend fun getOfflineQueue(): List<OfflineAction> {
        return offlineQueue.toList()
    }
    
    override suspend fun removeFromOfflineQueue(actionId: String) {
        offlineQueue.removeAll { 
            when (it) {
                is OfflineAction.SendMessage -> it.id == actionId
                is OfflineAction.AnalyzeImage -> it.id == actionId
                is OfflineAction.AnalyzeSymptoms -> it.id == actionId
            }
        }
    }
    
    override suspend fun clearOfflineQueue() {
        offlineQueue.clear()
    }
    
    override suspend fun setLastSyncTime(timestamp: Instant) {
        lastSyncTime = timestamp
    }
    
    override suspend fun getLastSyncTime(): Instant? {
        return lastSyncTime
    }
    
    override suspend fun isOnline(): Boolean {
        return isOnlineStatus
    }
    
    fun setOnlineStatus(online: Boolean) {
        isOnlineStatus = online
    }
} 