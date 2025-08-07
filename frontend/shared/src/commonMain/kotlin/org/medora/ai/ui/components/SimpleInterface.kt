package org.medora.ai.ui.components

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.*
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

@Composable
fun SimpleInterface(
    onCommand: (String) -> Unit,
    onVoiceInput: () -> Unit,
    language: String = "en"
) {
    var currentResponse by remember { mutableStateOf("Hello! I am your health assistant.") }
    var isListening by remember { mutableStateOf(false) }
    
    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(Color(0xFFF5F7FA))
            .padding(16.dp),
        horizontalAlignment = Alignment.CenterHorizontally
    ) {
        // Header
        HeaderSection(language)
        
        Spacer(modifier = Modifier.height(24.dp))
        
        // Response Area
        ResponseArea(currentResponse)
        
        Spacer(modifier = Modifier.height(24.dp))
        
        // Voice Button
        VoiceButton(
            isListening = isListening,
            onVoiceClick = {
                isListening = !isListening
                if (isListening) {
                    onVoiceInput()
                }
            }
        )
        
        Spacer(modifier = Modifier.height(24.dp))
        
        // Command Grid
        CommandGrid(onCommand = onCommand)
        
        Spacer(modifier = Modifier.height(24.dp))
        
        // Emergency Button
        EmergencyButton(onCommand = onCommand)
        
        Spacer(modifier = Modifier.height(16.dp))
        
        // Help Button
        HelpButton(onCommand = onCommand)
    }
}

@Composable
private fun HeaderSection(language: String) {
    Card(
        modifier = Modifier.fillMaxWidth(),
        elevation = 4.dp,
        shape = RoundedCornerShape(16.dp)
    ) {
        Column(
            modifier = Modifier.padding(20.dp),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            Text(
                text = "🏥 Health Assistant",
                fontSize = 28.sp,
                fontWeight = FontWeight.Bold,
                color = Color(0xFF2C3E50)
            )
            
            Spacer(modifier = Modifier.height(12.dp))
            
            Row(
                horizontalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                LanguageButton(
                    text = "English",
                    isSelected = language == "en",
                    onClick = { /* Handle language change */ }
                )
                LanguageButton(
                    text = "हिंदी",
                    isSelected = language == "hi",
                    onClick = { /* Handle language change */ }
                )
            }
        }
    }
}

@Composable
private fun LanguageButton(
    text: String,
    isSelected: Boolean,
    onClick: () -> Unit
) {
    Button(
        onClick = onClick,
        colors = ButtonDefaults.buttonColors(
            backgroundColor = if (isSelected) Color(0xFF3498DB) else Color.White,
            contentColor = if (isSelected) Color.White else Color(0xFF3498DB)
        ),
        shape = RoundedCornerShape(25.dp),
        border = androidx.compose.foundation.BorderStroke(
            2.dp,
            Color(0xFF3498DB)
        )
    ) {
        Text(text = text, fontSize = 14.sp)
    }
}

@Composable
private fun ResponseArea(response: String) {
    Card(
        modifier = Modifier.fillMaxWidth(),
        elevation = 4.dp,
        shape = RoundedCornerShape(16.dp)
    ) {
        Column(
            modifier = Modifier.padding(24.dp),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            Text(
                text = response,
                fontSize = 18.sp,
                color = Color(0xFF2C3E50),
                lineHeight = 24.sp,
                modifier = Modifier.fillMaxWidth()
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            Row(
                horizontalArrangement = Arrangement.spacedBy(12.dp)
            ) {
                ActionButton(
                    text = "🔄 Repeat",
                    onClick = { /* Handle repeat */ }
                )
                ActionButton(
                    text = "🐌 Slow",
                    onClick = { /* Handle slow */ }
                )
            }
        }
    }
}

@Composable
private fun ActionButton(
    text: String,
    onClick: () -> Unit
) {
    Button(
        onClick = onClick,
        colors = ButtonDefaults.buttonColors(
            backgroundColor = Color(0xFFECF0F1),
            contentColor = Color(0xFF2C3E50)
        ),
        shape = RoundedCornerShape(25.dp)
    ) {
        Text(text = text, fontSize = 14.sp)
    }
}

@Composable
private fun VoiceButton(
    isListening: Boolean,
    onVoiceClick: () -> Unit
) {
    Button(
        onClick = onVoiceClick,
        modifier = Modifier
            .size(120.dp)
            .clip(CircleShape),
        colors = ButtonDefaults.buttonColors(
            backgroundColor = if (isListening) Color(0xFFFF6B6B) else Color(0xFF667EEA)
        ),
        elevation = ButtonDefaults.elevation(
            defaultElevation = 8.dp,
            pressedElevation = 12.dp
        )
    ) {
        Text(
            text = if (isListening) "🎤 Listening..." else "🎤 Tap to Speak",
            fontSize = 16.sp,
            color = Color.White,
            fontWeight = FontWeight.Bold
        )
    }
}

@Composable
private fun CommandGrid(onCommand: (String) -> Unit) {
    val commands = listOf(
        Command("start", "🏥", "Start", Color(0xFF4CAF50)),
        Command("help", "❓", "Help", Color(0xFF2196F3)),
        Command("symptoms", "🤒", "Symptoms", Color(0xFFFF9800)),
        Command("medicine", "💊", "Medicine", Color(0xFF9C27B0)),
        Command("doctor", "👨‍⚕️", "Doctor", Color(0xFF2196F3)),
        Command("emergency", "🚨", "Emergency", Color(0xFFF44336))
    )
    
    LazyVerticalGrid(
        columns = GridCells.Fixed(2),
        horizontalArrangement = Arrangement.spacedBy(16.dp),
        verticalArrangement = Arrangement.spacedBy(16.dp),
        modifier = Modifier.fillMaxWidth()
    ) {
        items(commands.size) { index ->
            val command = commands[index]
            CommandButton(
                command = command,
                onClick = { onCommand(command.id) }
            )
        }
    }
}

@Composable
private fun CommandButton(
    command: Command,
    onClick: () -> Unit
) {
    Button(
        onClick = onClick,
        modifier = Modifier
            .fillMaxWidth()
            .height(120.dp),
        colors = ButtonDefaults.buttonColors(
            backgroundColor = command.color
        ),
        shape = RoundedCornerShape(16.dp),
        elevation = ButtonDefaults.elevation(
            defaultElevation = 4.dp,
            pressedElevation = 8.dp
        )
    ) {
        Column(
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            Text(
                text = command.icon,
                fontSize = 32.sp
            )
            Spacer(modifier = Modifier.height(8.dp))
            Text(
                text = command.text,
                fontSize = 16.sp,
                color = Color.White,
                fontWeight = FontWeight.Bold
            )
        }
    }
}

@Composable
private fun EmergencyButton(onCommand: (String) -> Unit) {
    Button(
        onClick = { onCommand("emergency") },
        modifier = Modifier
            .fillMaxWidth()
            .height(60.dp),
        colors = ButtonDefaults.buttonColors(
            backgroundColor = Color(0xFFFF6B6B)
        ),
        shape = RoundedCornerShape(16.dp),
        elevation = ButtonDefaults.elevation(
            defaultElevation = 6.dp,
            pressedElevation = 10.dp
        )
    ) {
        Text(
            text = "🚨 EMERGENCY",
            fontSize = 20.sp,
            color = Color.White,
            fontWeight = FontWeight.Bold
        )
    }
}

@Composable
private fun HelpButton(onCommand: (String) -> Unit) {
    OutlinedButton(
        onClick = { onCommand("help") },
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(25.dp),
        border = androidx.compose.foundation.BorderStroke(
            2.dp,
            Color(0xFFF39C12)
        )
    ) {
        Text(
            text = "❓ Need Help?",
            fontSize = 16.sp,
            color = Color(0xFFF39C12),
            fontWeight = FontWeight.Medium
        )
    }
}

data class Command(
    val id: String,
    val icon: String,
    val text: String,
    val color: Color
) 