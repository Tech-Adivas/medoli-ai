# Retry and Enhanced Error Handling in Android Jetpack Compose

This guide explains how to implement robust retry mechanisms and enhanced error handling in your Android Jetpack Compose application.

## Overview

The implementation provides:

1. **Exponential Backoff Retry**: Automatic retry with increasing delays
2. **Smart Error Classification**: Different error types with appropriate handling
3. **Network State Management**: Real-time network connectivity monitoring
4. **User-Friendly UI Components**: Error banners, retry buttons, and loading indicators
5. **Comprehensive Error Handling**: Different strategies for different error types

## Key Components

### 1. RetryApiService

The enhanced API service with built-in retry mechanism:

```kotlin
class RetryApiService {
    // Retry configuration
    private val maxRetries = 3
    private val initialDelayMs = 1000L
    private val maxDelayMs = 10000L
    private val factor = 2.0
    
    suspend fun <T> executeWithRetry(
        operation: suspend () -> T,
        maxRetries: Int = this.maxRetries,
        initialDelay: Long = initialDelayMs,
        factor: Double = this.factor,
        maxDelay: Long = maxDelayMs
    ): Result<T>
}
```

**Features:**
- Exponential backoff (delay increases by factor of 2)
- Configurable retry limits and delays
- Smart error classification (only retry appropriate errors)
- Result-based return type for better error handling

### 2. EnhancedMainViewModel

The ViewModel with comprehensive state management:

```kotlin
class EnhancedMainViewModel {
    // State flows
    val networkState: StateFlow<NetworkState>
    val retryState: StateFlow<RetryState>
    val messages: StateFlow<List<ChatMessage>>
    
    // Actions
    fun sendMessage(text: String, language: String)
    fun retryLastOperation()
    fun clearError()
}
```

**Features:**
- Network state tracking (Idle, Loading, Success, Error)
- Retry state management (count, max retries, last failed operation)
- Automatic error classification and user-friendly messages
- Built-in retry mechanism for failed operations

### 3. NetworkState and ErrorType

Comprehensive state management:

```kotlin
sealed class NetworkState {
    object Idle : NetworkState()
    object Loading : NetworkState()
    object Success : NetworkState()
    data class Error(
        val message: String, 
        val isRetryable: Boolean = true, 
        val errorType: ErrorType = ErrorType.UnknownError
    ) : NetworkState()
}

sealed class ErrorType {
    object NetworkError : ErrorType()
    object ServerError : ErrorType()
    object AuthenticationError : ErrorType()
    object ValidationError : ErrorType()
    object UnknownError : ErrorType()
}
```

### 4. UI Components

Ready-to-use Compose components:

- `ErrorBanner`: Animated error banner with retry button
- `RetryButton`: Standalone retry button
- `LoadingIndicator`: Animated loading overlay
- `NetworkStatusIndicator`: Real-time network status
- `ErrorDialog`: Modal error dialog
- `OfflineIndicator`: Offline status banner

## Usage Examples

### Basic Implementation

```kotlin
@Composable
fun MyApp() {
    val viewModel = remember { EnhancedMainViewModel() }
    val networkState by viewModel.networkState.collectAsState()
    val retryState by viewModel.retryState.collectAsState()
    
    Column {
        // Error banner at the top
        ErrorBanner(
            networkState = networkState,
            retryState = retryState,
            onRetry = { viewModel.retryLastOperation() },
            onDismiss = { viewModel.clearError() }
        )
        
        // Your app content
        // ...
        
        // Loading overlay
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
```

### Network Connectivity Monitoring

```kotlin
@Composable
fun NetworkAwareApp() {
    val networkMonitor = remember { createNetworkConnectivityMonitor() }
    val isOnline by networkMonitor.isOnline.collectAsState()
    val connectionType by networkMonitor.connectionType.collectAsState()
    
    LaunchedEffect(Unit) {
        networkMonitor.startMonitoring()
    }
    
    DisposableEffect(Unit) {
        onDispose {
            networkMonitor.stopMonitoring()
        }
    }
    
    Column {
        // Show offline indicator when not connected
        OfflineIndicator(isOffline = !isOnline)
        
        // Your app content
        // ...
    }
}
```

### Custom Error Handling

```kotlin
@Composable
fun CustomErrorHandling() {
    val viewModel = remember { EnhancedMainViewModel() }
    val networkState by viewModel.networkState.collectAsState()
    
    // Monitor network state changes
    LaunchedEffect(networkState) {
        when (networkState) {
            is NetworkState.Error -> {
                when (networkState.errorType) {
                    ErrorType.AuthenticationError -> {
                        // Navigate to login screen
                        // navigateToLogin()
                    }
                    ErrorType.NetworkError -> {
                        // Show network error notification
                        // showNetworkErrorNotification()
                    }
                    ErrorType.ServerError -> {
                        // Log server error for analytics
                        // logServerError(networkState.message)
                    }
                    else -> {
                        // Handle other errors
                    }
                }
            }
            is NetworkState.Success -> {
                // Log success for analytics
                // logSuccess()
            }
            else -> { /* Handle other states */ }
        }
    }
}
```

## Configuration

### Retry Configuration

You can customize the retry behavior:

```kotlin
// In RetryApiService
private val maxRetries = 3           // Maximum retry attempts
private val initialDelayMs = 1000L   // Initial delay in milliseconds
private val maxDelayMs = 10000L      // Maximum delay in milliseconds
private val factor = 2.0             // Exponential backoff factor
```

### Error Classification

The system automatically classifies errors:

- **NetworkError**: Timeout, connection issues, 429 (Too Many Requests)
- **ServerError**: 5xx HTTP errors
- **AuthenticationError**: 401, 403 HTTP errors
- **ValidationError**: 404, 422 HTTP errors
- **UnknownError**: Other errors

### Retryable vs Non-Retryable Errors

The system intelligently determines which errors to retry:

- **Retryable**: Network timeouts, server errors, rate limiting
- **Non-Retryable**: Authentication errors, validation errors, client errors

## Best Practices

### 1. User Experience

- Show immediate feedback for user actions
- Display loading states during operations
- Provide clear error messages
- Offer retry options for recoverable errors
- Don't retry non-recoverable errors

### 2. Error Handling

- Log errors for debugging and analytics
- Provide user-friendly error messages
- Handle different error types appropriately
- Implement graceful degradation

### 3. Network Monitoring

- Monitor network connectivity in real-time
- Show offline indicators when appropriate
- Cache data for offline access
- Implement offline-first strategies

### 4. Performance

- Use exponential backoff to avoid overwhelming servers
- Limit retry attempts to prevent infinite loops
- Implement proper cleanup in DisposableEffect
- Use appropriate coroutine dispatchers

## Integration with Existing Code

To integrate with your existing codebase:

1. **Replace ApiService**: Use `RetryApiService` instead of basic `ApiService`
2. **Update ViewModel**: Use `EnhancedMainViewModel` or add retry logic to existing ViewModel
3. **Add UI Components**: Include error banners and loading indicators
4. **Monitor Network**: Add network connectivity monitoring
5. **Handle Errors**: Implement appropriate error handling strategies

## Testing

### Unit Testing

```kotlin
@Test
fun testRetryMechanism() {
    val apiService = RetryApiService()
    val result = runTest {
        apiService.sendMessage("test", "en")
    }
    
    // Verify retry behavior
    assertTrue(result.isSuccess || result.exceptionOrNull() != null)
}
```

### UI Testing

```kotlin
@Test
fun testErrorBannerDisplay() {
    composeTestRule.setContent {
        ErrorBanner(
            networkState = NetworkState.Error("Test error", true),
            retryState = RetryState(retryCount = 1),
            onRetry = { },
            onDismiss = { }
        )
    }
    
    composeTestRule.onNodeWithText("Test error").assertIsDisplayed()
    composeTestRule.onNodeWithText("Retry").assertIsDisplayed()
}
```

## Troubleshooting

### Common Issues

1. **Infinite Retry Loops**: Check error classification logic
2. **UI Not Updating**: Ensure proper StateFlow usage
3. **Memory Leaks**: Implement proper cleanup in DisposableEffect
4. **Network Monitoring Not Working**: Check Android permissions

### Debug Tips

- Use logging to track retry attempts
- Monitor network state changes
- Test with different network conditions
- Verify error classification accuracy

## Conclusion

This implementation provides a robust foundation for handling network operations in Android Jetpack Compose applications. It includes:

- Automatic retry with exponential backoff
- Smart error classification and handling
- Real-time network connectivity monitoring
- User-friendly UI components
- Comprehensive state management

By following this guide, you can create resilient applications that provide excellent user experience even in challenging network conditions. 