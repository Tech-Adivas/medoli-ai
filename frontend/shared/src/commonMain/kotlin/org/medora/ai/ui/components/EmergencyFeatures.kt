package org.medoli.ai.ui.components

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlinx.datetime.Clock

@Composable
fun EmergencyButton(
    onEmergencyActivated: () -> Unit,
    modifier: Modifier = Modifier
) {
    Button(
        onClick = onEmergencyActivated,
        modifier = modifier
            .size(80.dp)
            .background(
                color = Color(0xFFFF4444),
                shape = CircleShape
            ),
        colors = ButtonDefaults.buttonColors(
            containerColor = Color.Transparent
        ),
        elevation = ButtonDefaults.buttonElevation(defaultElevation = 8.dp)
    ) {
        Text(
            text = "🚨",
            fontSize = 24.sp,
            fontWeight = FontWeight.Bold
        )
    }
}

@Composable
fun EmergencyPanel(
    onSOS: () -> Unit,
    onCallEmergency: () -> Unit,
    onShareLocation: () -> Unit,
    onContactDoctor: () -> Unit,
    isEmergencyMode: Boolean = false,
    modifier: Modifier = Modifier
) {
    Card(
        modifier = modifier
            .fillMaxWidth()
            .padding(16.dp),
        colors = CardDefaults.cardColors(
            containerColor = if (isEmergencyMode) 
                Color(0xFFFFEBEE) 
            else 
                MaterialTheme.colorScheme.surface
        ),
        elevation = CardDefaults.cardElevation(defaultElevation = 6.dp),
        shape = RoundedCornerShape(16.dp)
    ) {
        Column(
            modifier = Modifier.padding(20.dp),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            Text(
                text = if (isEmergencyMode) "🚨 EMERGENCY MODE" else "🆘 Emergency",
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
                color = if (isEmergencyMode) Color(0xFFD32F2F) else MaterialTheme.colorScheme.onSurface
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            if (isEmergencyMode) {
                Text(
                    text = "Emergency services have been notified",
                    style = MaterialTheme.typography.bodyMedium,
                    color = Color(0xFFD32F2F),
                    fontWeight = FontWeight.Medium
                )
                Spacer(modifier = Modifier.height(16.dp))
            }
            
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.spacedBy(12.dp)
            ) {
                EmergencyActionButton(
                    text = "🚨 SOS",
                    onClick = onSOS,
                    modifier = Modifier.weight(1f),
                    isEmergency = true
                )
                
                EmergencyActionButton(
                    text = "📞 Call",
                    onClick = onCallEmergency,
                    modifier = Modifier.weight(1f),
                    isEmergency = true
                )
            }
            
            Spacer(modifier = Modifier.height(12.dp))
            
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.spacedBy(12.dp)
            ) {
                EmergencyActionButton(
                    text = "📍 Location",
                    onClick = onShareLocation,
                    modifier = Modifier.weight(1f),
                    isEmergency = false
                )
                
                EmergencyActionButton(
                    text = "👨‍⚕️ Doctor",
                    onClick = onContactDoctor,
                    modifier = Modifier.weight(1f),
                    isEmergency = false
                )
            }
        }
    }
}

@Composable
private fun EmergencyActionButton(
    text: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    isEmergency: Boolean = false
) {
    Button(
        onClick = onClick,
        modifier = modifier,
        colors = ButtonDefaults.buttonColors(
            containerColor = if (isEmergency) 
                Color(0xFFFF4444) 
            else 
                MaterialTheme.colorScheme.secondary
        ),
        shape = RoundedCornerShape(12.dp),
        elevation = ButtonDefaults.buttonElevation(defaultElevation = 4.dp)
    ) {
        Text(
            text = text,
            fontSize = 14.sp,
            fontWeight = FontWeight.Bold,
            color = Color.White
        )
    }
}

@Composable
fun HealthStatusIndicator(
    heartRate: Int? = null,
    bloodPressure: String? = null,
    temperature: Float? = null,
    oxygenLevel: Int? = null,
    onViewDetails: () -> Unit,
    modifier: Modifier = Modifier
) {
    Card(
        modifier = modifier
            .fillMaxWidth()
            .padding(16.dp),
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.tertiaryContainer
        ),
        elevation = CardDefaults.cardElevation(defaultElevation = 4.dp),
        shape = RoundedCornerShape(16.dp)
    ) {
        Column(
            modifier = Modifier.padding(16.dp)
        ) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(
                    text = "💓 Health Status",
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = FontWeight.Bold,
                    color = MaterialTheme.colorScheme.onTertiaryContainer
                )
                
                TextButton(onClick = onViewDetails) {
                    Text(
                        text = "View Details",
                        color = MaterialTheme.colorScheme.primary
                    )
                }
            }
            
            Spacer(modifier = Modifier.height(12.dp))
            
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceEvenly
            ) {
                VitalSignCard(
                    label = "Heart Rate",
                    value = heartRate?.toString() ?: "N/A",
                    unit = "bpm",
                    icon = "❤️"
                )
                
                VitalSignCard(
                    label = "Blood Pressure",
                    value = bloodPressure ?: "N/A",
                    unit = "",
                    icon = "🩸"
                )
            }
            
            Spacer(modifier = Modifier.height(8.dp))
            
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceEvenly
            ) {
                VitalSignCard(
                    label = "Temperature",
                    value = temperature?.toString() ?: "N/A",
                    unit = "°F",
                    icon = "🌡️"
                )
                
                VitalSignCard(
                    label = "Oxygen",
                    value = oxygenLevel?.toString() ?: "N/A",
                    unit = "%",
                    icon = "🫁"
                )
            }
        }
    }
}

@Composable
private fun VitalSignCard(
    label: String,
    value: String,
    unit: String,
    icon: String,
    modifier: Modifier = Modifier
) {
    Card(
        modifier = modifier,
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.surface
        ),
        shape = RoundedCornerShape(8.dp)
    ) {
        Column(
            modifier = Modifier.padding(8.dp),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            Text(
                text = icon,
                fontSize = 20.sp
            )
            
            Text(
                text = label,
                style = MaterialTheme.typography.labelSmall,
                color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
            )
            
            Text(
                text = "$value$unit",
                style = MaterialTheme.typography.bodyMedium,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurface
            )
        }
    }
} 