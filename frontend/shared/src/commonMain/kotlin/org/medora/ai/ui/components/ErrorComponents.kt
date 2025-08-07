package org.medora.ai.ui.components

import androidx.compose.animation.*
import androidx.compose.animation.core.*
import androidx.compose.foundation.layout.*
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import org.medora.ai.viewmodel.NetworkState
import org.medora.ai.viewmodel.ErrorType
import org.medora.ai.viewmodel.RetryState

@Composable
fun ErrorBanner(
    networkState: NetworkState,
    retryState: RetryState,
    onRetry: () -> Unit,
    onDismiss: () -> Unit,
    modifier: Modifier = Modifier
) {
    AnimatedVisibility(
        visible = networkState is NetworkState.Error,
        enter = slideInVertically(
            initialOffsetY = { -it },
            animationSpec = tween(durationMillis = 300)
        ) + fadeIn(animationSpec = tween(durationMillis = 300)),
        exit = slideOutVertically(
            targetOffsetY = { -it },
            animationSpec = tween(durationMillis = 300)
        ) + fadeOut(animationSpec = tween(durationMillis = 300))
    ) {
        if (networkState is NetworkState.Error) {
            Card(
                modifier = modifier.fillMaxWidth(),
                colors = CardDefaults.cardColors(
                    containerColor = when (networkState.errorType) {
                        ErrorType.NetworkError -> MaterialTheme.colorScheme.errorContainer
                        ErrorType.ServerError -> MaterialTheme.colorScheme.errorContainer
                        ErrorType.AuthenticationError -> MaterialTheme.colorScheme.tertiaryContainer
                        ErrorType.ValidationError -> MaterialTheme.colorScheme.secondaryContainer
                        ErrorType.UnknownError -> MaterialTheme.colorScheme.errorContainer
                    }
                )
            ) {
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(16.dp),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Icon(
                        imageVector = getErrorIcon(networkState.errorType),
                        contentDescription = "Error",
                        tint = getErrorIconColor(networkState.errorType),
                        modifier = Modifier.size(24.dp)
                    )
                    
                    Spacer(modifier = Modifier.width(12.dp))
                    
                    Column(modifier = Modifier.weight(1f)) {
                        Text(
                            text = networkState.message,
                            style = MaterialTheme.typography.bodyMedium,
                            color = getErrorTextColor(networkState.errorType)
                        )
                        
                        if (retryState.retryCount > 0) {
                            Text(
                                text = "Retry attempt ${retryState.retryCount}/${retryState.maxRetries}",
                                style = MaterialTheme.typography.bodySmall,
                                color = getErrorTextColor(networkState.errorType).copy(alpha = 0.7f)
                            )
                        }
                    }
                    
                    if (networkState.isRetryable && retryState.retryCount < retryState.maxRetries) {
                        TextButton(
                            onClick = onRetry,
                            enabled = retryState.retryCount < retryState.maxRetries
                        ) {
                            Text("Retry")
                        }
                    }
                    
                    IconButton(onClick = onDismiss) {
                        Icon(
                            imageVector = Icons.Default.Close,
                            contentDescription = "Dismiss",
                            tint = getErrorTextColor(networkState.errorType)
                        )
                    }
                }
            }
        }
    }
}

@Composable
fun RetryButton(
    retryState: RetryState,
    onRetry: () -> Unit,
    modifier: Modifier = Modifier
) {
    if (retryState.lastFailedOperation != null) {
        Button(
            onClick = onRetry,
            enabled = retryState.retryCount < retryState.maxRetries,
            modifier = modifier
        ) {
            Icon(
                imageVector = Icons.Default.Refresh,
                contentDescription = "Retry",
                modifier = Modifier.size(16.dp)
            )
            Spacer(modifier = Modifier.width(8.dp))
            Text(
                text = if (retryState.retryCount > 0) {
                    "Retry (${retryState.retryCount}/${retryState.maxRetries})"
                } else {
                    "Retry"
                }
            )
        }
    }
}

@Composable
fun LoadingIndicator(
    isLoading: Boolean,
    modifier: Modifier = Modifier
) {
    AnimatedVisibility(
        visible = isLoading,
        enter = fadeIn(animationSpec = tween(durationMillis = 200)),
        exit = fadeOut(animationSpec = tween(durationMillis = 200))
    ) {
        Box(
            modifier = modifier.fillMaxSize(),
            contentAlignment = Alignment.Center
        ) {
            Card(
                colors = CardDefaults.cardColors(
                    containerColor = MaterialTheme.colorScheme.surface
                ),
                elevation = CardDefaults.cardElevation(defaultElevation = 8.dp)
            ) {
                Row(
                    modifier = Modifier.padding(16.dp),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    CircularProgressIndicator(
                        modifier = Modifier.size(24.dp),
                        strokeWidth = 2.dp
                    )
                    Spacer(modifier = Modifier.width(12.dp))
                    Text(
                        text = "Loading...",
                        style = MaterialTheme.typography.bodyMedium
                    )
                }
            }
        }
    }
}

@Composable
fun NetworkStatusIndicator(
    networkState: NetworkState,
    modifier: Modifier = Modifier
) {
    when (networkState) {
        is NetworkState.Loading -> {
            Row(
                modifier = modifier.padding(8.dp),
                verticalAlignment = Alignment.CenterVertically
            ) {
                CircularProgressIndicator(
                    modifier = Modifier.size(16.dp),
                    strokeWidth = 2.dp
                )
                Spacer(modifier = Modifier.width(8.dp))
                Text(
                    text = "Connecting...",
                    style = MaterialTheme.typography.bodySmall
                )
            }
        }
        is NetworkState.Success -> {
            Row(
                modifier = modifier.padding(8.dp),
                verticalAlignment = Alignment.CenterVertically
            ) {
                Icon(
                    imageVector = Icons.Default.CheckCircle,
                    contentDescription = "Success",
                    tint = MaterialTheme.colorScheme.primary,
                    modifier = Modifier.size(16.dp)
                )
                Spacer(modifier = Modifier.width(8.dp))
                Text(
                    text = "Connected",
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.primary
                )
            }
        }
        is NetworkState.Error -> {
            Row(
                modifier = modifier.padding(8.dp),
                verticalAlignment = Alignment.CenterVertically
            ) {
                Icon(
                    imageVector = getErrorIcon(networkState.errorType),
                    contentDescription = "Error",
                    tint = getErrorIconColor(networkState.errorType),
                    modifier = Modifier.size(16.dp)
                )
                Spacer(modifier = Modifier.width(8.dp))
                Text(
                    text = "Connection Error",
                    style = MaterialTheme.typography.bodySmall,
                    color = getErrorTextColor(networkState.errorType)
                )
            }
        }
        else -> { /* No indicator for idle state */ }
    }
}

@Composable
fun ErrorDialog(
    networkState: NetworkState,
    retryState: RetryState,
    onRetry: () -> Unit,
    onDismiss: () -> Unit,
    onConfirm: () -> Unit = onDismiss
) {
    if (networkState is NetworkState.Error) {
        AlertDialog(
            onDismissRequest = onDismiss,
            icon = {
                Icon(
                    imageVector = getErrorIcon(networkState.errorType),
                    contentDescription = "Error",
                    tint = getErrorIconColor(networkState.errorType)
                )
            },
            title = {
                Text(
                    text = when (networkState.errorType) {
                        ErrorType.NetworkError -> "Network Error"
                        ErrorType.ServerError -> "Server Error"
                        ErrorType.AuthenticationError -> "Authentication Error"
                        ErrorType.ValidationError -> "Validation Error"
                        ErrorType.UnknownError -> "Error"
                    }
                )
            },
            text = {
                Column {
                    Text(
                        text = networkState.message,
                        style = MaterialTheme.typography.bodyMedium
                    )
                    if (retryState.retryCount > 0) {
                        Spacer(modifier = Modifier.height(8.dp))
                        Text(
                            text = "Retry attempt ${retryState.retryCount}/${retryState.maxRetries}",
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    }
                }
            },
            confirmButton = {
                if (networkState.isRetryable && retryState.retryCount < retryState.maxRetries) {
                    TextButton(onClick = onRetry) {
                        Text("Retry")
                    }
                } else {
                    TextButton(onClick = onConfirm) {
                        Text("OK")
                    }
                }
            },
            dismissButton = {
                TextButton(onClick = onDismiss) {
                    Text("Cancel")
                }
            }
        )
    }
}

@Composable
fun OfflineIndicator(
    isOffline: Boolean,
    modifier: Modifier = Modifier
) {
    AnimatedVisibility(
        visible = isOffline,
        enter = slideInVertically(
            initialOffsetY = { -it },
            animationSpec = tween(durationMillis = 300)
        ) + fadeIn(animationSpec = tween(durationMillis = 300)),
        exit = slideOutVertically(
            targetOffsetY = { -it },
            animationSpec = tween(durationMillis = 300)
        ) + fadeOut(animationSpec = tween(durationMillis = 300))
    ) {
        Card(
            modifier = modifier.fillMaxWidth(),
            colors = CardDefaults.cardColors(
                containerColor = MaterialTheme.colorScheme.errorContainer
            )
        ) {
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(12.dp),
                verticalAlignment = Alignment.CenterVertically
            ) {
                Icon(
                    imageVector = Icons.Default.WifiOff,
                    contentDescription = "Offline",
                    tint = MaterialTheme.colorScheme.onErrorContainer,
                    modifier = Modifier.size(20.dp)
                )
                Spacer(modifier = Modifier.width(8.dp))
                Text(
                    text = "You're offline. Some features may not work.",
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onErrorContainer
                )
            }
        }
    }
}

// Helper functions
private fun getErrorIcon(errorType: ErrorType): ImageVector {
    return when (errorType) {
        ErrorType.NetworkError -> Icons.Default.WifiOff
        ErrorType.ServerError -> Icons.Default.CloudOff
        ErrorType.AuthenticationError -> Icons.Default.Lock
        ErrorType.ValidationError -> Icons.Default.Warning
        ErrorType.UnknownError -> Icons.Default.Error
    }
}

private fun getErrorIconColor(errorType: ErrorType) = when (errorType) {
    ErrorType.NetworkError -> MaterialTheme.colorScheme.error
    ErrorType.ServerError -> MaterialTheme.colorScheme.error
    ErrorType.AuthenticationError -> MaterialTheme.colorScheme.tertiary
    ErrorType.ValidationError -> MaterialTheme.colorScheme.secondary
    ErrorType.UnknownError -> MaterialTheme.colorScheme.error
}

private fun getErrorTextColor(errorType: ErrorType) = when (errorType) {
    ErrorType.NetworkError -> MaterialTheme.colorScheme.onErrorContainer
    ErrorType.ServerError -> MaterialTheme.colorScheme.onErrorContainer
    ErrorType.AuthenticationError -> MaterialTheme.colorScheme.onTertiaryContainer
    ErrorType.ValidationError -> MaterialTheme.colorScheme.onSecondaryContainer
    ErrorType.UnknownError -> MaterialTheme.colorScheme.onErrorContainer
} 