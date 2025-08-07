package org.medoli.ai.sync

import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import org.medoli.ai.database.DatabaseService
import org.medoli.ai.database.OfflineAction
import org.medoli.ai.network.ApiService
import kotlinx.datetime.Clock

interface SyncService {
    suspend fun syncOfflineData()
    suspend fun syncMessages()
    suspend fun syncMedicalAnalyses()
    suspend fun syncSymptomAnalyses()
    suspend fun processOfflineQueue()
    fun getSyncStatus(): SyncStatus
    fun isOnline(): Boolean
}

data class SyncStatus(
    val isOnline: Boolean = false,
    val lastSyncTime: kotlinx.datetime.Instant? = null,
    val pendingActions: Int = 0,
    val isSyncing: Boolean = false,
    val error: String? = null
)

class SyncServiceImpl(
    private val databaseService: DatabaseService,
    private val apiService: ApiService
) : SyncService {
    
    private val _syncStatus = MutableStateFlow(SyncStatus())
    val syncStatus: StateFlow<SyncStatus> = _syncStatus.asStateFlow()
    
    override suspend fun syncOfflineData() {
        if (!isOnline()) {
            _syncStatus.value = _syncStatus.value.copy(
                error = "No internet connection"
            )
            return
        }
        
        try {
            _syncStatus.value = _syncStatus.value.copy(isSyncing = true)
            
            // Sync all data types
            syncMessages()
            syncMedicalAnalyses()
            syncSymptomAnalyses()
            processOfflineQueue()
            
            // Update sync time
            val currentTime = Clock.System.now()
            databaseService.setLastSyncTime(currentTime)
            _syncStatus.value = _syncStatus.value.copy(
                lastSyncTime = currentTime,
                isSyncing = false,
                error = null
            )
            
        } catch (e: Exception) {
            _syncStatus.value = _syncStatus.value.copy(
                isSyncing = false,
                error = "Sync failed: ${e.message}"
            )
        }
    }
    
    override suspend fun syncMessages() {
        // TODO: Implement message synchronization
        // This would sync local messages with the server
        // and download new messages from the server
    }
    
    override suspend fun syncMedicalAnalyses() {
        // TODO: Implement medical analysis synchronization
        // This would sync local medical analyses with the server
    }
    
    override suspend fun syncSymptomAnalyses() {
        // TODO: Implement symptom analysis synchronization
        // This would sync local symptom analyses with the server
    }
    
    override suspend fun processOfflineQueue() {
        val offlineQueue = databaseService.getOfflineQueue()
        var processedCount = 0
        
        for (action in offlineQueue) {
            try {
                when (action) {
                    is OfflineAction.SendMessage -> {
                        // Send message to API
                        apiService.sendMessage(action.text, action.language)
                        databaseService.removeFromOfflineQueue(action.id)
                        processedCount++
                    }
                    is OfflineAction.AnalyzeImage -> {
                        // Analyze image with API
                        apiService.analyzeMedicalImage(action.imageData, action.imageType)
                        databaseService.removeFromOfflineQueue(action.id)
                        processedCount++
                    }
                    is OfflineAction.AnalyzeSymptoms -> {
                        // Analyze symptoms with API
                        apiService.analyzeSymptoms(action.symptoms, action.language)
                        databaseService.removeFromOfflineQueue(action.id)
                        processedCount++
                    }
                }
            } catch (e: Exception) {
                // Keep action in queue for retry
                // Could implement retry logic here
            }
        }
        
        _syncStatus.value = _syncStatus.value.copy(
            pendingActions = databaseService.getOfflineQueue().size
        )
    }
    
    override fun getSyncStatus(): SyncStatus = _syncStatus.value
    
    override fun isOnline(): Boolean {
        val online = databaseService.isOnline()
        _syncStatus.value = _syncStatus.value.copy(isOnline = online)
        return online
    }
    
    fun updateOnlineStatus(online: Boolean) {
        if (databaseService is org.medoli.ai.database.InMemoryDatabaseService) {
            databaseService.setOnlineStatus(online)
        }
        _syncStatus.value = _syncStatus.value.copy(isOnline = online)
    }
    
    fun getPendingActionsCount(): Int {
        return databaseService.getOfflineQueue().size
    }
} 