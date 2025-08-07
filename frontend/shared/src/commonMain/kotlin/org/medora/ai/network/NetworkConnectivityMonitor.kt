package org.medora.ai.network

import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow

interface NetworkConnectivityMonitor {
    val isOnline: StateFlow<Boolean>
    val connectionType: StateFlow<ConnectionType>
    
    fun startMonitoring()
    fun stopMonitoring()
}

enum class ConnectionType {
    NONE,
    WIFI,
    MOBILE,
    ETHERNET,
    UNKNOWN
}

class DefaultNetworkConnectivityMonitor : NetworkConnectivityMonitor {
    private val _isOnline = MutableStateFlow(true) // Default to true for optimistic UI
    override val isOnline: StateFlow<Boolean> = _isOnline.asStateFlow()
    
    private val _connectionType = MutableStateFlow(ConnectionType.UNKNOWN)
    override val connectionType: StateFlow<ConnectionType> = _connectionType.asStateFlow()
    
    override fun startMonitoring() {
        // Platform-specific implementation will be provided
        // For now, we'll use a default implementation
    }
    
    override fun stopMonitoring() {
        // Platform-specific implementation will be provided
    }
    
    fun updateConnectivityStatus(isOnline: Boolean, connectionType: ConnectionType = ConnectionType.UNKNOWN) {
        _isOnline.value = isOnline
        _connectionType.value = connectionType
    }
}

// Platform-specific implementations
expect fun createNetworkConnectivityMonitor(): NetworkConnectivityMonitor 