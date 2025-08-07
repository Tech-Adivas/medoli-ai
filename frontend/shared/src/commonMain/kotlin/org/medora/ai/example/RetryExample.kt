package org.medora.ai.example

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import org.medora.ai.viewmodel.EnhancedMainViewModel
import org.medora.ai.viewmodel.NetworkState
import org.medora.ai.ui.components.*
import org.medora.ai.network.NetworkConnectivityMonitor
import org.medora.ai.network.createNetworkConnectivityMonitor

/**
 * Comprehensive example demonstrating retry and error handling mechanisms
 * in Android Jetpack Compose
 */
@Composable
fun RetryAndErrorHandlingExample() {
    val viewModel = remember { EnhancedMainViewModel() }
    val networkState by viewModel.networkState.collectAsState()
    val retryState by viewModel.retryState.collectAsState()
    val messages by viewModel.messages.collectAsState()
    
    // Network connectivity monitoring
    val networkMonitor = remember { createNetworkConnectivityMonitor() }
    val isOnline by networkMonitor.isOnline.collectAsState()
    val connectionType by networkMonitor.connectionType.collectAsState()
    
    // Start monitoring when the component is first created
    LaunchedEffect(Unit) {
        networkMonitor.startMonitoring()
    }
    
    // Clean up when the component is destroyed
    DisposableEffect(Unit) {
        onDispose {
            networkMonitor.stopMonitoring()
        }
    }
    
    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(16.dp)
    ) {
        // Network status display
        NetworkStatusCard(
            isOnline = isOnline,
            connectionType = connectionType,
            networkState = networkState
        )
        
        Spacer(modifier = Modifier.height(16.dp))
        
        // Error banner
        ErrorBanner(
            networkState = networkState,
            retryState = retryState,
            onRetry = { viewModel.retryLastOperation() },
            onDismiss = { viewModel.clearError() }
        )
        
        Spacer(modifier = Modifier.height(16.dp))
        
        // Action buttons
        ActionButtons(viewModel = viewModel)
        
        Spacer(modifier = Modifier.height(16.dp))
        
        // Messages display
        MessagesDisplay(messages = messages)
        
        // Loading indicator
        LoadingIndicator(
            isLoading = networkState is NetworkState.Loading
        )
        
        // Error dialog
        ErrorDialog(
            networkState = networkState,
            retryState = retryState,
            onRetry = { viewModel.retryLastOperation() },
            onDismiss = { viewModel.clearError() }
        )
    }
}

@Composable
fun NetworkStatusCard(
    isOnline: Boolean,
    connectionType: org.medora.ai.network.ConnectionType,
    networkState: NetworkState
) {
    Card(
        modifier = Modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(
            containerColor = if (isOnline) 
                MaterialTheme.colorScheme.primaryContainer 
            else 
                MaterialTheme.colorScheme.errorContainer
        )
    ) {
        Column(
            modifier = Modifier.padding(16.dp)
        ) {
            Text(
                text = "Network Status",
                style = MaterialTheme.typography.titleMedium
            )
            
            Spacer(modifier = Modifier.height(8.dp))
            
            Row(
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(
                    text = "Status: ${if (isOnline) "Online" else "Offline"}",
                    style = MaterialTheme.typography.bodyMedium
                )
                
                Spacer(modifier = Modifier.width(16.dp))
                
                Text(
                    text = "Type: ${connectionType.name}",
                    style = MaterialTheme.typography.bodyMedium
                )
            }
            
            Spacer(modifier = Modifier.height(8.dp))
            
            NetworkStatusIndicator(networkState = networkState)
        }
    }
}

@Composable
fun ActionButtons(viewModel: EnhancedMainViewModel) {
    Column(
        modifier = Modifier.fillMaxWidth(),
        verticalArrangement = Arrangement.spacedBy(8.dp)
    ) {
        Button(
            onClick = { 
                viewModel.sendMessage("Hello, this is a test message", "en")
            },
            modifier = Modifier.fillMaxWidth()
        ) {
            Text("Send Test Message")
        }
        
        Button(
            onClick = { 
                viewModel.analyzeSymptoms(
                    listOf("fever", "cough", "fatigue"), 
                    "en"
                )
            },
            modifier = Modifier.fillMaxWidth()
        ) {
            Text("Analyze Symptoms")
        }
        
        Button(
            onClick = { 
                viewModel.login("test@example.com", "password123")
            },
            modifier = Modifier.fillMaxWidth()
        ) {
            Text("Test Login")
        }
        
        Button(
            onClick = { viewModel.clearMessages() },
            modifier = Modifier.fillMaxWidth()
        ) {
            Text("Clear Messages")
        }
        
        // Retry button
        RetryButton(
            retryState = viewModel.retryState.value,
            onRetry = { viewModel.retryLastOperation() },
            modifier = Modifier.fillMaxWidth()
        )
    }
}

@Composable
fun MessagesDisplay(messages: List<org.medora.ai.model.ChatMessage>) {
    Card(
        modifier = Modifier.fillMaxWidth()
    ) {
        Column(
            modifier = Modifier.padding(16.dp)
        ) {
            Text(
                text = "Messages (${messages.size})",
                style = MaterialTheme.typography.titleMedium
            )
            
            Spacer(modifier = Modifier.height(8.dp))
            
            if (messages.isEmpty()) {
                Text(
                    text = "No messages yet. Try sending a message!",
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant
                )
            } else {
                messages.forEach { message ->
                    Card(
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(vertical = 4.dp),
                        colors = CardDefaults.cardColors(
                            containerColor = if (message.isUser) 
                                MaterialTheme.colorScheme.primaryContainer 
                            else 
                                MaterialTheme.colorScheme.secondaryContainer
                        )
                    ) {
                        Column(
                            modifier = Modifier.padding(12.dp)
                        ) {
                            Text(
                                text = if (message.isUser) "You" else "AI",
                                style = MaterialTheme.typography.labelSmall,
                                color = MaterialTheme.colorScheme.onSurfaceVariant
                            )
                            
                            Spacer(modifier = Modifier.height(4.dp))
                            
                            Text(
                                text = message.text,
                                style = MaterialTheme.typography.bodyMedium
                            )
                        }
                    }
                }
            }
        }
    }
}

/**
 * Usage example showing how to integrate the retry mechanism in your app
 */
@Composable
fun IntegrationExample() {
    val viewModel = remember { EnhancedMainViewModel() }
    val networkState by viewModel.networkState.collectAsState()
    val retryState by viewModel.retryState.collectAsState()
    
    // Monitor network state changes
    LaunchedEffect(networkState) {
        when (networkState) {
            is NetworkState.Error -> {
                // Log error for analytics
                println("Network error: ${networkState.message}")
                
                // Show user-friendly notification if needed
                if (!networkState.isRetryable) {
                    // Show permanent error dialog
                }
            }
            is NetworkState.Success -> {
                // Log success for analytics
                println("Operation completed successfully")
            }
            is NetworkState.Loading -> {
                // Show loading state
            }
            else -> { /* Idle state */ }
        }
    }
    
    // Monitor retry attempts
    LaunchedEffect(retryState.retryCount) {
        if (retryState.retryCount > 0) {
            println("Retry attempt ${retryState.retryCount}/${retryState.maxRetries}")
        }
    }
    
    // Your app content here
    Column {
        // Error banner at the top
        ErrorBanner(
            networkState = networkState,
            retryState = retryState,
            onRetry = { viewModel.retryLastOperation() },
            onDismiss = { viewModel.clearError() }
        )
        
        // Your main app content
        // ...
        
        // Loading overlay
        LoadingIndicator(
            isLoading = networkState is NetworkState.Loading
        )
        
        // Error dialog for critical errors
        ErrorDialog(
            networkState = networkState,
            retryState = retryState,
            onRetry = { viewModel.retryLastOperation() },
            onDismiss = { viewModel.clearError() }
        )
    }
} 