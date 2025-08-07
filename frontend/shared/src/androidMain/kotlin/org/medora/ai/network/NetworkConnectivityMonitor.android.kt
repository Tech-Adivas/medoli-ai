package org.medora.ai.network

import android.content.Context
import android.net.ConnectivityManager
import android.net.Network
import android.net.NetworkCapabilities
import android.net.NetworkRequest
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow

actual fun createNetworkConnectivityMonitor(): NetworkConnectivityMonitor {
    return AndroidNetworkConnectivityMonitor()
}

class AndroidNetworkConnectivityMonitor : NetworkConnectivityMonitor {
    private val _isOnline = MutableStateFlow(true)
    override val isOnline: StateFlow<Boolean> = _isOnline.asStateFlow()
    
    private val _connectionType = MutableStateFlow(ConnectionType.UNKNOWN)
    override val connectionType: StateFlow<ConnectionType> = _connectionType.asStateFlow()
    
    private var connectivityManager: ConnectivityManager? = null
    private var networkCallback: ConnectivityManager.NetworkCallback? = null
    
    override fun startMonitoring() {
        // This will be implemented when we have access to Android context
        // For now, we'll use a default implementation
    }
    
    override fun stopMonitoring() {
        networkCallback?.let { callback ->
            connectivityManager?.unregisterNetworkCallback(callback)
        }
        networkCallback = null
        connectivityManager = null
    }
    
    fun initialize(context: Context) {
        connectivityManager = context.getSystemService(Context.CONNECTIVITY_SERVICE) as ConnectivityManager
        
        networkCallback = object : ConnectivityManager.NetworkCallback() {
            override fun onAvailable(network: Network) {
                updateConnectivityStatus(true, getConnectionType(network))
            }
            
            override fun onLost(network: Network) {
                updateConnectivityStatus(false, ConnectionType.NONE)
            }
            
            override fun onCapabilitiesChanged(network: Network, networkCapabilities: NetworkCapabilities) {
                updateConnectivityStatus(true, getConnectionType(network))
            }
        }
        
        // Register network callback
        val networkRequest = NetworkRequest.Builder()
            .addCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET)
            .build()
        
        networkCallback?.let { callback ->
            connectivityManager?.registerNetworkCallback(networkRequest, callback)
        }
        
        // Check initial state
        checkInitialConnectivity()
    }
    
    private fun checkInitialConnectivity() {
        val activeNetwork = connectivityManager?.activeNetwork
        val networkCapabilities = connectivityManager?.getNetworkCapabilities(activeNetwork)
        
        val isConnected = networkCapabilities?.hasCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET) == true
        val connectionType = activeNetwork?.let { getConnectionType(it) } ?: ConnectionType.NONE
        
        updateConnectivityStatus(isConnected, connectionType)
    }
    
    private fun getConnectionType(network: Network): ConnectionType {
        val networkCapabilities = connectivityManager?.getNetworkCapabilities(network)
        
        return when {
            networkCapabilities?.hasTransport(NetworkCapabilities.TRANSPORT_WIFI) == true -> ConnectionType.WIFI
            networkCapabilities?.hasTransport(NetworkCapabilities.TRANSPORT_CELLULAR) == true -> ConnectionType.MOBILE
            networkCapabilities?.hasTransport(NetworkCapabilities.TRANSPORT_ETHERNET) == true -> ConnectionType.ETHERNET
            else -> ConnectionType.UNKNOWN
        }
    }
    
    private fun updateConnectivityStatus(isOnline: Boolean, connectionType: ConnectionType) {
        _isOnline.value = isOnline
        _connectionType.value = connectionType
    }
} 