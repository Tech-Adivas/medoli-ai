package org.medora.ai

import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import org.medora.ai.ui.components.*
import org.medora.ai.viewmodel.MainViewModel
import androidx.compose.runtime.remember
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.compose.runtime.collectAsState
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.ui.unit.dp

@Composable
fun MainViewController() {
    val viewModel = remember { MainViewModel() }
    val messages by viewModel.messages.collectAsState()
    val isLoading by viewModel.isLoading.collectAsState()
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
                )
            )
        }
    ) { paddingValues ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(paddingValues)
        ) {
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
            
            // Chat input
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
        
        // Loading indicator
        if (isLoading) {
            LoadingIndicator()
        }
    }
} 