package org.medora.ai.wearos

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.wear.compose.material.*
import org.medoli.ai.viewmodel.MainViewModel
import org.medoli.ai.ui.components.*

class WearOSMainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        
        setContent {
            MedoliAIWearOSTheme {
                WearOSApp()
            }
        }
    }
}

@Composable
fun WearOSApp() {
    val viewModel = remember { MainViewModel() }
    val healthStatus by viewModel.healthStatus.collectAsState()
    val isEmergencyMode by viewModel.isEmergencyMode.collectAsState()
    val batteryStatus by viewModel.batteryStatus.collectAsState()
    val isVoiceListening by viewModel.isVoiceListening.collectAsState()
    
    var showQuickActions by remember { mutableStateOf(false) }
    var showHealthMetrics by remember { mutableStateOf(false) }
    
    Scaffold(
        timeText = {
            TimeText(
                modifier = Modifier.scaffoldPadding(
                    horizontal = true
                )
            )
        },
        vignette = {
            Vignette(vignettePosition = VignettePosition.TopAndBottom)
        }
    ) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(it),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.Center
        ) {
            // Main health status card
            WearOSHealthCard(
                healthStatus = healthStatus,
                batteryStatus = batteryStatus,
                isEmergencyMode = isEmergencyMode,
                onEmergencyActivate = { viewModel.activateEmergencyMode() }
            )
            
            Spacer(modifier = Modifier.height(8.dp))
            
            // Quick action buttons
            Row(
                horizontalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                WearOSActionButton(
                    text = "🎤",
                    onClick = {
                        if (isVoiceListening) {
                            viewModel.stopVoiceRecognition()
                        } else {
                            viewModel.startVoiceRecognition()
                        }
                    },
                    isActive = isVoiceListening
                )
                
                WearOSActionButton(
                    text = "📊",
                    onClick = { showHealthMetrics = !showHealthMetrics }
                )
                
                WearOSActionButton(
                    text = "⚡",
                    onClick = { showQuickActions = !showQuickActions }
                )
            }
            
            // Health metrics (expandable)
            if (showHealthMetrics) {
                Spacer(modifier = Modifier.height(8.dp))
                WearOSHealthMetrics(healthStatus = healthStatus)
            }
            
            // Quick actions (expandable)
            if (showQuickActions) {
                Spacer(modifier = Modifier.height(8.dp))
                WearOSQuickActions(
                    onSOS = { viewModel.activateEmergencyMode() },
                    onCallEmergency = { /* TODO: Implement emergency call */ },
                    onShareLocation = { /* TODO: Implement location sharing */ }
                )
            }
        }
    }
}

@Composable
fun WearOSHealthCard(
    healthStatus: HealthStatus?,
    batteryStatus: org.medoli.ai.performance.BatteryStatus?,
    isEmergencyMode: Boolean,
    onEmergencyActivate: () -> Unit,
    modifier: Modifier = Modifier
) {
    Card(
        modifier = modifier
            .fillMaxWidth()
            .padding(8.dp),
        colors = CardDefaults.cardColors(
            containerColor = if (isEmergencyMode) 
                Color(0xFFFF4444) 
            else 
                MaterialTheme.colorScheme.surface
        )
    ) {
        Column(
            modifier = Modifier.padding(12.dp),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            Text(
                text = if (isEmergencyMode) "🚨 EMERGENCY" else "💓 Health",
                style = MaterialTheme.typography.titleMedium,
                fontWeight = FontWeight.Bold,
                color = if (isEmergencyMode) Color.White else MaterialTheme.colorScheme.onSurface
            )
            
            Spacer(modifier = Modifier.height(4.dp))
            
            // Heart rate display
            healthStatus?.heartRate?.let { heartRate ->
                Text(
                    text = "$heartRate bpm",
                    style = MaterialTheme.typography.titleLarge,
                    fontWeight = FontWeight.Bold,
                    color = if (isEmergencyMode) Color.White else MaterialTheme.colorScheme.primary
                )
            }
            
            // Battery status
            batteryStatus?.let { battery ->
                Row(
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Text(
                        text = "🔋 ${battery.level.toInt()}%",
                        style = MaterialTheme.typography.bodySmall,
                        color = if (isEmergencyMode) Color.White else MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
                    )
                    
                    if (battery.isCharging) {
                        Text(
                            text = "⚡",
                            style = MaterialTheme.typography.bodySmall
                        )
                    }
                }
            }
            
            // Emergency button
            if (!isEmergencyMode) {
                Spacer(modifier = Modifier.height(8.dp))
                Button(
                    onClick = onEmergencyActivate,
                    colors = ButtonDefaults.buttonColors(
                        containerColor = Color(0xFFFF4444)
                    ),
                    modifier = Modifier.size(40.dp)
                ) {
                    Text(
                        text = "🚨",
                        fontSize = 16.sp
                    )
                }
            }
        }
    }
}

@Composable
fun WearOSActionButton(
    text: String,
    onClick: () -> Unit,
    isActive: Boolean = false,
    modifier: Modifier = Modifier
) {
    Button(
        onClick = onClick,
        modifier = modifier.size(48.dp),
        colors = ButtonDefaults.buttonColors(
            containerColor = if (isActive) 
                MaterialTheme.colorScheme.primary 
            else 
                MaterialTheme.colorScheme.secondary
        )
    ) {
        Text(
            text = text,
            fontSize = 18.sp
        )
    }
}

@Composable
fun WearOSHealthMetrics(
    healthStatus: HealthStatus?,
    modifier: Modifier = Modifier
) {
    Card(
        modifier = modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.surfaceVariant
        )
    ) {
        Column(
            modifier = Modifier.padding(8.dp)
        ) {
            Text(
                text = "📊 Metrics",
                style = MaterialTheme.typography.titleSmall,
                fontWeight = FontWeight.Bold
            )
            
            Spacer(modifier = Modifier.height(4.dp))
            
            Row(
                horizontalArrangement = Arrangement.SpaceEvenly,
                modifier = Modifier.fillMaxWidth()
            ) {
                WearOSMetricItem(
                    label = "BP",
                    value = healthStatus?.bloodPressure?.let { "${it.systolic}/${it.diastolic}" } ?: "N/A"
                )
                
                WearOSMetricItem(
                    label = "O₂",
                    value = healthStatus?.oxygenLevel?.toString() ?: "N/A"
                )
                
                WearOSMetricItem(
                    label = "🌡️",
                    value = healthStatus?.temperature?.toString() ?: "N/A"
                )
            }
        }
    }
}

@Composable
fun WearOSMetricItem(
    label: String,
    value: String,
    modifier: Modifier = Modifier
) {
    Column(
        modifier = modifier,
        horizontalAlignment = Alignment.CenterHorizontally
    ) {
        Text(
            text = label,
            style = MaterialTheme.typography.labelSmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant
        )
        
        Text(
            text = value,
            style = MaterialTheme.typography.bodySmall,
            fontWeight = FontWeight.Medium
        )
    }
}

@Composable
fun WearOSQuickActions(
    onSOS: () -> Unit,
    onCallEmergency: () -> Unit,
    onShareLocation: () -> Unit,
    modifier: Modifier = Modifier
) {
    Card(
        modifier = modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.tertiaryContainer
        )
    ) {
        Column(
            modifier = Modifier.padding(8.dp)
        ) {
            Text(
                text = "⚡ Quick Actions",
                style = MaterialTheme.typography.titleSmall,
                fontWeight = FontWeight.Bold
            )
            
            Spacer(modifier = Modifier.height(4.dp))
            
            Row(
                horizontalArrangement = Arrangement.SpaceEvenly,
                modifier = Modifier.fillMaxWidth()
            ) {
                WearOSQuickActionButton(
                    text = "🚨",
                    onClick = onSOS
                )
                
                WearOSQuickActionButton(
                    text = "📞",
                    onClick = onCallEmergency
                )
                
                WearOSQuickActionButton(
                    text = "📍",
                    onClick = onShareLocation
                )
            }
        }
    }
}

@Composable
fun WearOSQuickActionButton(
    text: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier
) {
    Button(
        onClick = onClick,
        modifier = modifier.size(40.dp),
        colors = ButtonDefaults.buttonColors(
            containerColor = MaterialTheme.colorScheme.primary
        )
    ) {
        Text(
            text = text,
            fontSize = 14.sp
        )
    }
}

@Composable
fun MedoliAIWearOSTheme(content: @Composable () -> Unit) {
    MaterialTheme(content = content)
} 