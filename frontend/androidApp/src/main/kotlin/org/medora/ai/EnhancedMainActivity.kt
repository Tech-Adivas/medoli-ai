package org.medora.ai

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import org.medora.ai.viewmodel.EnhancedMainViewModel
import org.medora.ai.viewmodel.NetworkState
import org.medora.ai.ui.components.*
import org.medora.ai.model.ChatMessage

class EnhancedMainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            MedoraAITheme {
                Surface(
                    modifier = Modifier.fillMaxSize(),
                    color = MaterialTheme.colorScheme.background
                ) {
                    EnhancedMedoraAIApp()
                }
            }
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun EnhancedMedoraAIApp() {
    val viewModel = remember { EnhancedMainViewModel() }
    val messages by viewModel.messages.collectAsState()
    val networkState by viewModel.networkState.collectAsState()
    val retryState by viewModel.retryState.collectAsState()
    val selectedLanguage by viewModel.selectedLanguage.collectAsState()
    
    var messageText by remember { mutableStateOf("") }
    var isListening by remember { mutableStateOf(false) }
    
    val languages = listOf(
        "en" to "English",
        "hi" to "हिंदी",
        "ta" to "தமிழ்",
        "te" to "తెలుగు",
        "bn" to "বাংলা",
        "mr" to "मराठी",
        "gu" to "ગુજરાતી",
        "kn" to "ಕನ್ನಡ",
        "ml" to "മലയാളം",
        "pa" to "ਪੰਜਾਬੀ",
        "or" to "ଓଡ଼ିଆ",
        "as" to "অসমীয়া"
    )
    
    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Medora AI") },
                colors = TopAppBarDefaults.topAppBarColors(
                    containerColor = MaterialTheme.colorScheme.primaryContainer,
                    titleContentColor = MaterialTheme.colorScheme.onPrimaryContainer
                ),
                actions = {
                    // Network status indicator in top bar
                    NetworkStatusIndicator(
                        networkState = networkState,
                        modifier = Modifier.padding(end = 16.dp)
                    )
                }
            )
        }
    ) { paddingValues ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(paddingValues)
        ) {
            // Error banner at the top
            ErrorBanner(
                networkState = networkState,
                retryState = retryState,
                onRetry = { viewModel.retryLastOperation() },
                onDismiss = { viewModel.clearError() },
                modifier = Modifier.padding(horizontal = 16.dp, vertical = 8.dp)
            )
            
            // Language selector
            LanguageSelector(
                selectedLanguage = selectedLanguage,
                onLanguageSelected = { viewModel.setLanguage(it) },
                languages = languages
            )
            
            // Chat messages
            LazyColumn(
                modifier = Modifier
                    .weight(1f)
                    .padding(horizontal = 16.dp),
                verticalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                items(messages) { message ->
                    ChatMessageBubble(message = message)
                }
            }
            
            // Chat input with retry button
            Column(
                modifier = Modifier.padding(16.dp)
            ) {
                // Retry button if there's a failed operation
                RetryButton(
                    retryState = retryState,
                    onRetry = { viewModel.retryLastOperation() },
                    modifier = Modifier.fillMaxWidth()
                )
                
                Spacer(modifier = Modifier.height(8.dp))
                
                ChatInput(
                    messageText = messageText,
                    onMessageTextChange = { messageText = it },
                    onSendMessage = {
                        viewModel.sendMessage(messageText, selectedLanguage)
                        messageText = ""
                    },
                    onVoiceInput = {
                        isListening = !isListening
                        // TODO: Implement voice recognition
                    },
                    isListening = isListening
                )
            }
        }
        
        // Loading indicator overlay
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

@Composable
fun MedoraAITheme(content: @Composable () -> Unit) {
    MaterialTheme(content = content)
}

// Placeholder components (you'll need to implement these based on your existing UI)
@Composable
fun LanguageSelector(
    selectedLanguage: String,
    onLanguageSelected: (String) -> Unit,
    languages: List<Pair<String, String>>
) {
    // Implementation for language selector
    Text("Language: $selectedLanguage")
}

@Composable
fun ChatMessageBubble(message: ChatMessage) {
    // Implementation for chat message bubble
    Card(
        modifier = Modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(
            containerColor = if (message.isUser) 
                MaterialTheme.colorScheme.primaryContainer 
            else 
                MaterialTheme.colorScheme.secondaryContainer
        )
    ) {
        Text(
            text = message.text,
            modifier = Modifier.padding(16.dp)
        )
    }
}

@Composable
fun ChatInput(
    messageText: String,
    onMessageTextChange: (String) -> Unit,
    onSendMessage: () -> Unit,
    onVoiceInput: () -> Unit,
    isListening: Boolean
) {
    Row(
        modifier = Modifier.fillMaxWidth(),
        verticalAlignment = androidx.compose.ui.Alignment.CenterVertically
    ) {
        OutlinedTextField(
            value = messageText,
            onValueChange = onMessageTextChange,
            modifier = Modifier.weight(1f),
            placeholder = { Text("Type your message...") }
        )
        
        Spacer(modifier = Modifier.width(8.dp))
        
        IconButton(onClick = onVoiceInput) {
            Icon(
                imageVector = if (isListening) 
                    androidx.compose.material.icons.Icons.Default.Mic 
                else 
                    androidx.compose.material.icons.Icons.Default.MicNone,
                contentDescription = "Voice input"
            )
        }
        
        IconButton(onClick = onSendMessage) {
            Icon(
                imageVector = androidx.compose.material.icons.Icons.Default.Send,
                contentDescription = "Send message"
            )
        }
    }
} 