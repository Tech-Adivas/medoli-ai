package org.medora.ai.watchos

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import org.medoli.ai.viewmodel.MainViewModel
import org.medoli.ai.ui.components.*

@Composable
fun WatchOSApp() {
    val viewModel = remember { MainViewModel() }
    val healthStatus by viewModel.healthStatus.collectAsState()
    val isEmergencyMode by viewModel.isEmergencyMode.collectAsState()
    val batteryStatus by viewModel.batteryStatus.collectAsState()
    val isVoiceListening by viewModel.isVoiceListening.collectAsState()
    
    var showHealthMetrics by remember { mutableStateOf(false) }
    var showQuickActions by remember { mutableStateOf(false) }
    
    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(8.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.Center
    ) {
        // Main health status card
        WatchOSHealthCard(
            healthStatus = healthStatus,
            batteryStatus = batteryStatus,
            isEmergencyMode = isEmergencyMode,
            onEmergencyActivate = { viewModel.activateEmergencyMode() }
        )
        
        Spacer(modifier = Modifier.height(8.dp))
        
        // Action buttons
        Row(
            horizontalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            WatchOSActionButton(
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
            
            WatchOSActionButton(
                text = "📊",
                onClick = { showHealthMetrics = !showHealthMetrics }
            )
            
            WatchOSActionButton(
                text = "⚡",
                onClick = { showQuickActions = !showQuickActions }
            )
        }
        
        // Health metrics (expandable)
        if (showHealthMetrics) {
            Spacer(modifier = Modifier.height(8.dp))
            WatchOSHealthMetrics(healthStatus = healthStatus)
        }
        
        // Quick actions (expandable)
        if (showQuickActions) {
            Spacer(modifier = Modifier.height(8.dp))
            WatchOSQuickActions(
                onSOS = { viewModel.activateEmergencyMode() },
                onCallEmergency = { /* TODO: Implement emergency call */ },
                onShareLocation = { /* TODO: Implement location sharing */ }
            )
        }
    }
}

@Composable
fun WatchOSHealthCard(
    healthStatus: HealthStatus?,
    batteryStatus: org.medoli.ai.performance.BatteryStatus?,
    isEmergencyMode: Boolean,
    onEmergencyActivate: () -> Unit,
    modifier: Modifier = Modifier
) {
    Card(
        modifier = modifier
            .fillMaxWidth()
            .padding(4.dp),
        colors = CardDefaults.cardColors(
            containerColor = if (isEmergencyMode) 
                Color(0xFFFF4444) 
            else 
                MaterialTheme.colorScheme.surface
        ),
        shape = MaterialTheme.shapes.medium
    ) {
        Column(
            modifier = Modifier.padding(8.dp),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            Text(
                text = if (isEmergencyMode) "🚨" else "💓",
                style = MaterialTheme.typography.titleMedium,
                fontWeight = FontWeight.Bold,
                color = if (isEmergencyMode) Color.White else MaterialTheme.colorScheme.onSurface
            )
            
            // Heart rate display
            healthStatus?.heartRate?.let { heartRate ->
                Text(
                    text = "$heartRate",
                    style = MaterialTheme.typography.titleLarge,
                    fontWeight = FontWeight.Bold,
                    color = if (isEmergencyMode) Color.White else MaterialTheme.colorScheme.primary
                )
                
                Text(
                    text = "bpm",
                    style = MaterialTheme.typography.labelSmall,
                    color = if (isEmergencyMode) Color.White else MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
                )
            }
            
            // Battery status
            batteryStatus?.let { battery ->
                Row(
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Text(
                        text = "🔋 ${battery.level.toInt()}%",
                        style = MaterialTheme.typography.labelSmall,
                        color = if (isEmergencyMode) Color.White else MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
                    )
                    
                    if (battery.isCharging) {
                        Text(
                            text = "⚡",
                            style = MaterialTheme.typography.labelSmall
                        )
                    }
                }
            }
            
            // Emergency button
            if (!isEmergencyMode) {
                Spacer(modifier = Modifier.height(4.dp))
                Button(
                    onClick = onEmergencyActivate,
                    colors = ButtonDefaults.buttonColors(
                        containerColor = Color(0xFFFF4444)
                    ),
                    modifier = Modifier.size(32.dp)
                ) {
                    Text(
                        text = "🚨",
                        fontSize = 12.sp
                    )
                }
            }
        }
    }
}

@Composable
fun WatchOSActionButton(
    text: String,
    onClick: () -> Unit,
    isActive: Boolean = false,
    modifier: Modifier = Modifier
) {
    Button(
        onClick = onClick,
        modifier = modifier.size(40.dp),
        colors = ButtonDefaults.buttonColors(
            containerColor = if (isActive) 
                MaterialTheme.colorScheme.primary 
            else 
                MaterialTheme.colorScheme.secondary
        ),
        shape = MaterialTheme.shapes.small
    ) {
        Text(
            text = text,
            fontSize = 16.sp
        )
    }
}

@Composable
fun WatchOSHealthMetrics(
    healthStatus: HealthStatus?,
    modifier: Modifier = Modifier
) {
    Card(
        modifier = modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.surfaceVariant
        ),
        shape = MaterialTheme.shapes.small
    ) {
        Column(
            modifier = Modifier.padding(6.dp)
        ) {
            Text(
                text = "📊",
                style = MaterialTheme.typography.titleSmall,
                fontWeight = FontWeight.Bold
            )
            
            Spacer(modifier = Modifier.height(2.dp))
            
            Row(
                horizontalArrangement = Arrangement.SpaceEvenly,
                modifier = Modifier.fillMaxWidth()
            ) {
                WatchOSMetricItem(
                    label = "BP",
                    value = healthStatus?.bloodPressure?.let { "${it.systolic}/${it.diastolic}" } ?: "N/A"
                )
                
                WatchOSMetricItem(
                    label = "O₂",
                    value = healthStatus?.oxygenLevel?.toString() ?: "N/A"
                )
                
                WatchOSMetricItem(
                    label = "🌡️",
                    value = healthStatus?.temperature?.toString() ?: "N/A"
                )
            }
        }
    }
}

@Composable
fun WatchOSMetricItem(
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
            style = MaterialTheme.typography.labelSmall,
            fontWeight = FontWeight.Medium
        )
    }
}

@Composable
fun WatchOSQuickActions(
    onSOS: () -> Unit,
    onCallEmergency: () -> Unit,
    onShareLocation: () -> Unit,
    modifier: Modifier = Modifier
) {
    Card(
        modifier = modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.tertiaryContainer
        ),
        shape = MaterialTheme.shapes.small
    ) {
        Column(
            modifier = Modifier.padding(6.dp)
        ) {
            Text(
                text = "⚡",
                style = MaterialTheme.typography.titleSmall,
                fontWeight = FontWeight.Bold
            )
            
            Spacer(modifier = Modifier.height(2.dp))
            
            Row(
                horizontalArrangement = Arrangement.SpaceEvenly,
                modifier = Modifier.fillMaxWidth()
            ) {
                WatchOSQuickActionButton(
                    text = "🚨",
                    onClick = onSOS
                )
                
                WatchOSQuickActionButton(
                    text = "📞",
                    onClick = onCallEmergency
                )
                
                WatchOSQuickActionButton(
                    text = "📍",
                    onClick = onShareLocation
                )
            }
        }
    }
}

@Composable
fun WatchOSQuickActionButton(
    text: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier
) {
    Button(
        onClick = onClick,
        modifier = modifier.size(32.dp),
        colors = ButtonDefaults.buttonColors(
            containerColor = MaterialTheme.colorScheme.primary
        ),
        shape = MaterialTheme.shapes.small
    ) {
        Text(
            text = text,
            fontSize = 12.sp
        )
    }
} 