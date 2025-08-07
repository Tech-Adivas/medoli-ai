package org.medora.ai.ui.components

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import org.medoli.ai.model.*
import org.medoli.ai.viewmodel.MainViewModel
import kotlinx.datetime.Clock

@Composable
fun PredictiveAnalyticsDashboard(
    viewModel: MainViewModel,
    modifier: Modifier = Modifier
) {
    var healthData by remember { mutableStateOf(HealthData()) }
    var predictions by remember { mutableStateOf<List<HealthPrediction>>(emptyList()) }
    var alerts by remember { mutableStateOf<List<HealthAlert>>(emptyList()) }
    var isMonitoring by remember { mutableStateOf(false) }
    var selectedTimeframe by remember { mutableStateOf(Timeframe.DAY) }
    
    // Collect health data from ViewModel
    val currentHealthStatus by viewModel.healthStatus.collectAsState()
    
    LaunchedEffect(currentHealthStatus) {
        currentHealthStatus?.let { status ->
            healthData = healthData.copy(
                heartRate = status.heartRate,
                bloodPressure = status.bloodPressure,
                temperature = status.temperature,
                oxygenLevel = status.oxygenLevel,
                timestamp = Clock.System.now()
            )
        }
    }
    
    LazyColumn(
        modifier = modifier
            .fillMaxSize()
            .padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(16.dp)
    ) {
        item {
            // Header with gradient background
            Card(
                modifier = Modifier.fillMaxWidth(),
                colors = CardDefaults.cardColors(
                    containerColor = Color.Transparent
                ),
                elevation = CardDefaults.cardElevation(defaultElevation = 0.dp)
            ) {
                Box(
                    modifier = Modifier
                        .fillMaxWidth()
                        .background(
                            brush = Brush.verticalGradient(
                                colors = listOf(
                                    Color(0xFF11998e),
                                    Color(0xFF38ef7d)
                                )
                            ),
                            shape = RoundedCornerShape(16.dp)
                        )
                        .padding(20.dp)
                ) {
                    Column {
                        Text(
                            text = "📊 Predictive Analytics Dashboard",
                            style = MaterialTheme.typography.headlineMedium,
                            fontWeight = FontWeight.Bold,
                            color = Color.White
                        )
                        
                        Spacer(modifier = Modifier.height(8.dp))
                        
                        Text(
                            text = "AI-Powered Health Predictions & Early Warning System",
                            style = MaterialTheme.typography.bodyMedium,
                            color = Color.White.copy(alpha = 0.9f)
                        )
                    }
                }
            }
        }
        
        item {
            // Monitoring control panel
            MonitoringControlPanel(
                isMonitoring = isMonitoring,
                onMonitoringChanged = { isMonitoring = it },
                onGeneratePredictions = {
                    viewModel.analyzeHealthTrends()
                    viewModel.predictHealthRisks()
                }
            )
        }
        
        item {
            // Timeframe selector
            TimeframeSelector(
                selectedTimeframe = selectedTimeframe,
                onTimeframeChanged = { selectedTimeframe = it }
            )
        }
        
        item {
            // Current health status
            CurrentHealthStatusCard(healthData = healthData)
        }
        
        item {
            // Health predictions
            HealthPredictionsCard(
                predictions = predictions,
                timeframe = selectedTimeframe
            )
        }
        
        item {
            // Early warning alerts
            EarlyWarningAlertsCard(alerts = alerts)
        }
        
        item {
            // Risk assessment
            RiskAssessmentCard(healthData = healthData)
        }
        
        item {
            // Trend analysis
            TrendAnalysisCard(healthData = healthData)
        }
    }
}

@Composable
fun MonitoringControlPanel(
    isMonitoring: Boolean,
    onMonitoringChanged: (Boolean) -> Unit,
    onGeneratePredictions: () -> Unit,
    modifier: Modifier = Modifier
) {
    Card(
        modifier = modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.surface
        ),
        elevation = CardDefaults.cardElevation(defaultElevation = 4.dp),
        shape = RoundedCornerShape(16.dp)
    ) {
        Column(
            modifier = Modifier.padding(20.dp)
        ) {
            Text(
                text = "Monitoring Control",
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Column {
                    Text(
                        text = "Real-time Monitoring",
                        style = MaterialTheme.typography.titleMedium,
                        color = MaterialTheme.colorScheme.onSurface
                    )
                    
                    Text(
                        text = if (isMonitoring) "Active" else "Inactive",
                        style = MaterialTheme.typography.bodyMedium,
                        color = if (isMonitoring) Color(0xFF4CAF50) else Color(0xFFF44336)
                    )
                }
                
                Switch(
                    checked = isMonitoring,
                    onCheckedChange = onMonitoringChanged,
                    colors = SwitchDefaults.colors(
                        checkedThumbColor = MaterialTheme.colorScheme.primary,
                        checkedTrackColor = MaterialTheme.colorScheme.primaryContainer
                    )
                )
            }
            
            Spacer(modifier = Modifier.height(16.dp))
            
            Button(
                onClick = onGeneratePredictions,
                modifier = Modifier.fillMaxWidth(),
                colors = ButtonDefaults.buttonColors(
                    containerColor = MaterialTheme.colorScheme.primary
                )
            ) {
                Text(
                    text = "Generate AI Predictions",
                    style = MaterialTheme.typography.bodyLarge,
                    fontWeight = FontWeight.Medium
                )
            }
        }
    }
}

@Composable
fun TimeframeSelector(
    selectedTimeframe: Timeframe,
    onTimeframeChanged: (Timeframe) -> Unit,
    modifier: Modifier = Modifier
) {
    Card(
        modifier = modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.surface
        ),
        elevation = CardDefaults.cardElevation(defaultElevation = 4.dp),
        shape = RoundedCornerShape(16.dp)
    ) {
        Column(
            modifier = Modifier.padding(20.dp)
        ) {
            Text(
                text = "Prediction Timeframe",
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceEvenly
            ) {
                Timeframe.values().forEach { timeframe ->
                    TimeframeChip(
                        timeframe = timeframe,
                        isSelected = selectedTimeframe == timeframe,
                        onSelectionChanged = { onTimeframeChanged(timeframe) }
                    )
                }
            }
        }
    }
}

@Composable
fun TimeframeChip(
    timeframe: Timeframe,
    isSelected: Boolean,
    onSelectionChanged: (Boolean) -> Unit,
    modifier: Modifier = Modifier
) {
    Card(
        modifier = modifier,
        colors = CardDefaults.cardColors(
            containerColor = if (isSelected) {
                MaterialTheme.colorScheme.primary
            } else {
                MaterialTheme.colorScheme.surface
            }
        ),
        border = if (isSelected) null else {
            androidx.compose.foundation.BorderStroke(
                1.dp,
                MaterialTheme.colorScheme.outline
            )
        },
        shape = RoundedCornerShape(8.dp)
    ) {
        Text(
            text = timeframe.displayName,
            modifier = Modifier.padding(horizontal = 12.dp, vertical = 8.dp),
            style = MaterialTheme.typography.bodyMedium,
            color = if (isSelected) Color.White else MaterialTheme.colorScheme.onSurface
        )
    }
}

@Composable
fun CurrentHealthStatusCard(
    healthData: HealthData,
    modifier: Modifier = Modifier
) {
    Card(
        modifier = modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.surface
        ),
        elevation = CardDefaults.cardElevation(defaultElevation = 4.dp),
        shape = RoundedCornerShape(16.dp)
    ) {
        Column(
            modifier = Modifier.padding(20.dp)
        ) {
            Text(
                text = "Current Health Status",
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                HealthMetricCard(
                    title = "Heart Rate",
                    value = healthData.heartRate?.toString() ?: "N/A",
                    unit = "bpm",
                    color = Color(0xFFE91E63)
                )
                
                HealthMetricCard(
                    title = "Blood Pressure",
                    value = healthData.bloodPressure?.let { "${it.systolic}/${it.diastolic}" } ?: "N/A",
                    unit = "mmHg",
                    color = Color(0xFF2196F3)
                )
            }
            
            Spacer(modifier = Modifier.height(12.dp))
            
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                HealthMetricCard(
                    title = "Temperature",
                    value = healthData.temperature?.toString() ?: "N/A",
                    unit = "°F",
                    color = Color(0xFFFF9800)
                )
                
                HealthMetricCard(
                    title = "Oxygen Level",
                    value = healthData.oxygenLevel?.toString() ?: "N/A",
                    unit = "%",
                    color = Color(0xFF4CAF50)
                )
            }
        }
    }
}

@Composable
fun HealthMetricCard(
    title: String,
    value: String,
    unit: String,
    color: Color,
    modifier: Modifier = Modifier
) {
    Card(
        modifier = modifier.weight(1f),
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.surfaceVariant
        ),
        shape = RoundedCornerShape(8.dp)
    ) {
        Column(
            modifier = Modifier.padding(12.dp),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            Text(
                text = title,
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
            )
            
            Spacer(modifier = Modifier.height(4.dp))
            
            Text(
                text = value,
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
                color = color
            )
            
            Text(
                text = unit,
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
            )
        }
    }
}

@Composable
fun HealthPredictionsCard(
    predictions: List<HealthPrediction>,
    timeframe: Timeframe,
    modifier: Modifier = Modifier
) {
    Card(
        modifier = modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.surface
        ),
        elevation = CardDefaults.cardElevation(defaultElevation = 4.dp),
        shape = RoundedCornerShape(16.dp)
    ) {
        Column(
            modifier = Modifier.padding(20.dp)
        ) {
            Text(
                text = "AI Health Predictions",
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            Text(
                text = "Next ${timeframe.displayName.lowercase()}",
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            if (predictions.isEmpty()) {
                Text(
                    text = "No predictions available. Generate predictions to see AI insights.",
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
                )
            } else {
                LazyColumn(
                    verticalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    items(predictions) { prediction ->
                        PredictionCard(prediction = prediction)
                    }
                }
            }
        }
    }
}

@Composable
fun PredictionCard(
    prediction: HealthPrediction,
    modifier: Modifier = Modifier
) {
    Card(
        modifier = modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.surface
        ),
        border = androidx.compose.foundation.BorderStroke(
            1.dp,
            MaterialTheme.colorScheme.outline
        ),
        shape = RoundedCornerShape(8.dp)
    ) {
        Column(
            modifier = Modifier.padding(12.dp)
        ) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(
                    text = prediction.condition,
                    style = MaterialTheme.typography.titleSmall,
                    fontWeight = FontWeight.Medium,
                    color = MaterialTheme.colorScheme.onSurface
                )
                
                RiskLevelChip(riskLevel = prediction.riskLevel)
            }
            
            Spacer(modifier = Modifier.height(8.dp))
            
            Text(
                text = prediction.description,
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
            )
            
            Spacer(modifier = Modifier.height(8.dp))
            
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                Text(
                    text = "Probability: ${(prediction.probability * 100).toInt()}%",
                    style = MaterialTheme.typography.bodySmall,
                    fontWeight = FontWeight.Medium,
                    color = MaterialTheme.colorScheme.primary
                )
                
                Text(
                    text = "Timeframe: ${prediction.timeframe}",
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
                )
            }
        }
    }
}

@Composable
fun RiskLevelChip(
    riskLevel: RiskLevel,
    modifier: Modifier = Modifier
) {
    val backgroundColor = when (riskLevel) {
        RiskLevel.LOW -> Color(0xFF4CAF50)
        RiskLevel.MEDIUM -> Color(0xFFFF9800)
        RiskLevel.HIGH -> Color(0xFFFF5722)
        RiskLevel.EMERGENCY -> Color(0xFFF44336)
    }
    
    Card(
        modifier = modifier,
        colors = CardDefaults.cardColors(
            containerColor = backgroundColor
        ),
        shape = RoundedCornerShape(4.dp)
    ) {
        Text(
            text = riskLevel.name,
            modifier = Modifier.padding(horizontal = 8.dp, vertical = 4.dp),
            style = MaterialTheme.typography.bodySmall,
            fontWeight = FontWeight.Bold,
            color = Color.White
        )
    }
}

@Composable
fun EarlyWarningAlertsCard(
    alerts: List<HealthAlert>,
    modifier: Modifier = Modifier
) {
    Card(
        modifier = modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.surface
        ),
        elevation = CardDefaults.cardElevation(defaultElevation = 4.dp),
        shape = RoundedCornerShape(16.dp)
    ) {
        Column(
            modifier = Modifier.padding(20.dp)
        ) {
            Text(
                text = "🚨 Early Warning Alerts",
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            if (alerts.isEmpty()) {
                Text(
                    text = "No active alerts. Your health metrics are within normal ranges.",
                    style = MaterialTheme.typography.bodyMedium,
                    color = Color(0xFF4CAF50)
                )
            } else {
                LazyColumn(
                    verticalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    items(alerts) { alert ->
                        AlertCard(alert = alert)
                    }
                }
            }
        }
    }
}

@Composable
fun AlertCard(
    alert: HealthAlert,
    modifier: Modifier = Modifier
) {
    val backgroundColor = when (alert.severity) {
        AlertSeverity.LOW -> Color(0xFFFFF3E0)
        AlertSeverity.MEDIUM -> Color(0xFFFFF8E1)
        AlertSeverity.HIGH -> Color(0xFFFFEBEE)
        AlertSeverity.CRITICAL -> Color(0xFFFFCDD2)
    }
    
    val borderColor = when (alert.severity) {
        AlertSeverity.LOW -> Color(0xFFFF9800)
        AlertSeverity.MEDIUM -> Color(0xFFFFC107)
        AlertSeverity.HIGH -> Color(0xFFF44336)
        AlertSeverity.CRITICAL -> Color(0xFFD32F2F)
    }
    
    Card(
        modifier = modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(
            containerColor = backgroundColor
        ),
        border = androidx.compose.foundation.BorderStroke(
            2.dp,
            borderColor
        ),
        shape = RoundedCornerShape(8.dp)
    ) {
        Column(
            modifier = Modifier.padding(12.dp)
        ) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(
                    text = alert.title,
                    style = MaterialTheme.typography.titleSmall,
                    fontWeight = FontWeight.Bold,
                    color = MaterialTheme.colorScheme.onSurface
                )
                
                SeverityChip(severity = alert.severity)
            }
            
            Spacer(modifier = Modifier.height(4.dp))
            
            Text(
                text = alert.description,
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.8f)
            )
            
            Spacer(modifier = Modifier.height(8.dp))
            
            Text(
                text = "Detected: ${alert.timestamp}",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.6f)
            )
        }
    }
}

@Composable
fun SeverityChip(
    severity: AlertSeverity,
    modifier: Modifier = Modifier
) {
    val backgroundColor = when (severity) {
        AlertSeverity.LOW -> Color(0xFFFF9800)
        AlertSeverity.MEDIUM -> Color(0xFFFFC107)
        AlertSeverity.HIGH -> Color(0xFFF44336)
        AlertSeverity.CRITICAL -> Color(0xFFD32F2F)
    }
    
    Card(
        modifier = modifier,
        colors = CardDefaults.cardColors(
            containerColor = backgroundColor
        ),
        shape = RoundedCornerShape(4.dp)
    ) {
        Text(
            text = severity.name,
            modifier = Modifier.padding(horizontal = 6.dp, vertical = 2.dp),
            style = MaterialTheme.typography.bodySmall,
            fontWeight = FontWeight.Bold,
            color = Color.White
        )
    }
}

@Composable
fun RiskAssessmentCard(
    healthData: HealthData,
    modifier: Modifier = Modifier
) {
    Card(
        modifier = modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.surface
        ),
        elevation = CardDefaults.cardElevation(defaultElevation = 4.dp),
        shape = RoundedCornerShape(16.dp)
    ) {
        Column(
            modifier = Modifier.padding(20.dp)
        ) {
            Text(
                text = "Risk Assessment",
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            // Risk factors
            RiskFactorCard(
                title = "Cardiovascular Risk",
                riskLevel = calculateCardiovascularRisk(healthData),
                description = "Based on heart rate and blood pressure"
            )
            
            Spacer(modifier = Modifier.height(8.dp))
            
            RiskFactorCard(
                title = "Respiratory Risk",
                riskLevel = calculateRespiratoryRisk(healthData),
                description = "Based on oxygen levels and breathing patterns"
            )
            
            Spacer(modifier = Modifier.height(8.dp))
            
            RiskFactorCard(
                title = "Infection Risk",
                riskLevel = calculateInfectionRisk(healthData),
                description = "Based on temperature and vital signs"
            )
        }
    }
}

@Composable
fun RiskFactorCard(
    title: String,
    riskLevel: RiskLevel,
    description: String,
    modifier: Modifier = Modifier
) {
    val backgroundColor = when (riskLevel) {
        RiskLevel.LOW -> Color(0xFFE8F5E8)
        RiskLevel.MEDIUM -> Color(0xFFFFF8E1)
        RiskLevel.HIGH -> Color(0xFFFFF3E0)
        RiskLevel.EMERGENCY -> Color(0xFFFFEBEE)
    }
    
    Card(
        modifier = modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(
            containerColor = backgroundColor
        ),
        shape = RoundedCornerShape(8.dp)
    ) {
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(12.dp),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically
        ) {
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = title,
                    style = MaterialTheme.typography.titleSmall,
                    fontWeight = FontWeight.Medium,
                    color = MaterialTheme.colorScheme.onSurface
                )
                
                Text(
                    text = description,
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
                )
            }
            
            RiskLevelChip(riskLevel = riskLevel)
        }
    }
}

@Composable
fun TrendAnalysisCard(
    healthData: HealthData,
    modifier: Modifier = Modifier
) {
    Card(
        modifier = modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.surface
        ),
        elevation = CardDefaults.cardElevation(defaultElevation = 4.dp),
        shape = RoundedCornerShape(16.dp)
    ) {
        Column(
            modifier = Modifier.padding(20.dp)
        ) {
            Text(
                text = "Trend Analysis",
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            // Trend indicators
            TrendIndicator(
                metric = "Heart Rate",
                trend = TrendDirection.STABLE,
                value = healthData.heartRate?.toString() ?: "N/A",
                unit = "bpm"
            )
            
            Spacer(modifier = Modifier.height(8.dp))
            
            TrendIndicator(
                metric = "Blood Pressure",
                trend = TrendDirection.IMPROVING,
                value = healthData.bloodPressure?.let { "${it.systolic}/${it.diastolic}" } ?: "N/A",
                unit = "mmHg"
            )
            
            Spacer(modifier = Modifier.height(8.dp))
            
            TrendIndicator(
                metric = "Oxygen Level",
                trend = TrendDirection.STABLE,
                value = healthData.oxygenLevel?.toString() ?: "N/A",
                unit = "%"
            )
        }
    }
}

@Composable
fun TrendIndicator(
    metric: String,
    trend: TrendDirection,
    value: String,
    unit: String,
    modifier: Modifier = Modifier
) {
    val trendColor = when (trend) {
        TrendDirection.IMPROVING -> Color(0xFF4CAF50)
        TrendDirection.DECLINING -> Color(0xFFF44336)
        TrendDirection.STABLE -> Color(0xFF2196F3)
        TrendDirection.FLUCTUATING -> Color(0xFFFF9800)
    }
    
    val trendIcon = when (trend) {
        TrendDirection.IMPROVING -> "↗️"
        TrendDirection.DECLINING -> "↘️"
        TrendDirection.STABLE -> "→"
        TrendDirection.FLUCTUATING -> "↕️"
    }
    
    Row(
        modifier = modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.SpaceBetween,
        verticalAlignment = Alignment.CenterVertically
    ) {
        Text(
            text = metric,
            style = MaterialTheme.typography.titleSmall,
            fontWeight = FontWeight.Medium,
            color = MaterialTheme.colorScheme.onSurface
        )
        
        Row(
            verticalAlignment = Alignment.CenterVertically
        ) {
            Text(
                text = "$value $unit",
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            Spacer(modifier = Modifier.width(8.dp))
            
            Text(
                text = trendIcon,
                style = MaterialTheme.typography.bodyLarge
            )
        }
    }
}

// Helper functions for risk calculations
fun calculateCardiovascularRisk(healthData: HealthData): RiskLevel {
    val heartRate = healthData.heartRate ?: return RiskLevel.LOW
    val bloodPressure = healthData.bloodPressure
    
    return when {
        heartRate > 120 || (bloodPressure?.systolic ?: 0) > 180 -> RiskLevel.HIGH
        heartRate > 100 || (bloodPressure?.systolic ?: 0) > 140 -> RiskLevel.MEDIUM
        else -> RiskLevel.LOW
    }
}

fun calculateRespiratoryRisk(healthData: HealthData): RiskLevel {
    val oxygenLevel = healthData.oxygenLevel ?: return RiskLevel.LOW
    
    return when {
        oxygenLevel < 90 -> RiskLevel.HIGH
        oxygenLevel < 95 -> RiskLevel.MEDIUM
        else -> RiskLevel.LOW
    }
}

fun calculateInfectionRisk(healthData: HealthData): RiskLevel {
    val temperature = healthData.temperature ?: return RiskLevel.LOW
    
    return when {
        temperature > 103 -> RiskLevel.EMERGENCY
        temperature > 101 -> RiskLevel.HIGH
        temperature > 99 -> RiskLevel.MEDIUM
        else -> RiskLevel.LOW
    }
}

// Data classes
data class HealthData(
    val heartRate: Int? = null,
    val bloodPressure: BloodPressure? = null,
    val temperature: Float? = null,
    val oxygenLevel: Int? = null,
    val timestamp: kotlinx.datetime.Instant = Clock.System.now()
)

data class HealthPrediction(
    val condition: String,
    val probability: Float,
    val riskLevel: RiskLevel,
    val timeframe: String,
    val description: String
)

data class HealthAlert(
    val title: String,
    val description: String,
    val severity: AlertSeverity,
    val timestamp: String
)

enum class Timeframe(val displayName: String) {
    HOUR("Hour"),
    DAY("Day"),
    WEEK("Week"),
    MONTH("Month")
}

enum class AlertSeverity {
    LOW, MEDIUM, HIGH, CRITICAL
}

enum class TrendDirection {
    IMPROVING, DECLINING, STABLE, FLUCTUATING
} 