package org.medora.ai.ui.components

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import org.medoli.ai.ai.*

@Composable
fun HealthTrendChart(
    healthData: List<HealthDataPoint>,
    trend: HealthTrend,
    modifier: Modifier = Modifier
) {
    Card(
        modifier = modifier
            .fillMaxWidth()
            .padding(16.dp),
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
                text = "📈 Health Trends",
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            // Trend indicator
            Row(
                verticalAlignment = Alignment.CenterVertically
            ) {
                val trendColor = when (trend) {
                    HealthTrend.IMPROVING -> Color(0xFF4CAF50)
                    HealthTrend.STABLE -> Color(0xFF2196F3)
                    HealthTrend.DECLINING -> Color(0xFFFF9800)
                    HealthTrend.CRITICAL -> Color(0xFFF44336)
                }
                
                val trendIcon = when (trend) {
                    HealthTrend.IMPROVING -> "📈"
                    HealthTrend.STABLE -> "➡️"
                    HealthTrend.DECLINING -> "📉"
                    HealthTrend.CRITICAL -> "⚠️"
                }
                
                Text(
                    text = trendIcon,
                    fontSize = 24.sp
                )
                
                Spacer(modifier = Modifier.width(8.dp))
                
                Text(
                    text = "Overall Trend: ${trend.name.lowercase().capitalize()}",
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = FontWeight.Medium,
                    color = trendColor
                )
            }
            
            Spacer(modifier = Modifier.height(16.dp))
            
            // Health metrics grid
            LazyVerticalGrid(
                columns = GridCells.Fixed(2),
                horizontalArrangement = Arrangement.spacedBy(12.dp),
                verticalArrangement = Arrangement.spacedBy(12.dp)
            ) {
                item {
                    HealthMetricCard(
                        title = "Heart Rate",
                        value = healthData.lastOrNull()?.heartRate?.toString() ?: "N/A",
                        unit = "bpm",
                        trend = "↗️ +5",
                        color = Color(0xFFE91E63)
                    )
                }
                
                item {
                    HealthMetricCard(
                        title = "Blood Pressure",
                        value = healthData.lastOrNull()?.bloodPressure?.let { "${it.systolic}/${it.diastolic}" } ?: "N/A",
                        unit = "mmHg",
                        trend = "➡️ Stable",
                        color = Color(0xFF9C27B0)
                    )
                }
                
                item {
                    HealthMetricCard(
                        title = "Temperature",
                        value = healthData.lastOrNull()?.temperature?.toString() ?: "N/A",
                        unit = "°F",
                        trend = "➡️ Normal",
                        color = Color(0xFFFF5722)
                    )
                }
                
                item {
                    HealthMetricCard(
                        title = "Oxygen Level",
                        value = healthData.lastOrNull()?.oxygenLevel?.toString() ?: "N/A",
                        unit = "%",
                        trend = "↗️ +2",
                        color = Color(0xFF00BCD4)
                    )
                }
            }
        }
    }
}

@Composable
private fun HealthMetricCard(
    title: String,
    value: String,
    unit: String,
    trend: String,
    color: Color,
    modifier: Modifier = Modifier
) {
    Card(
        modifier = modifier,
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.surfaceVariant
        ),
        shape = RoundedCornerShape(12.dp)
    ) {
        Column(
            modifier = Modifier.padding(12.dp),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            Text(
                text = title,
                style = MaterialTheme.typography.labelMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant
            )
            
            Spacer(modifier = Modifier.height(4.dp))
            
            Text(
                text = "$value$unit",
                style = MaterialTheme.typography.titleMedium,
                fontWeight = FontWeight.Bold,
                color = color
            )
            
            Spacer(modifier = Modifier.height(4.dp))
            
            Text(
                text = trend,
                style = MaterialTheme.typography.labelSmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant
            )
        }
    }
}

@Composable
fun RiskPredictionCard(
    predictions: List<HealthRiskPrediction>,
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
            modifier = Modifier.padding(20.dp)
        ) {
            Text(
                text = "⚠️ Health Risk Predictions",
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onTertiaryContainer
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            predictions.forEach { prediction ->
                RiskPredictionItem(prediction = prediction)
                Spacer(modifier = Modifier.height(12.dp))
            }
        }
    }
}

@Composable
private fun RiskPredictionItem(
    prediction: HealthRiskPrediction,
    modifier: Modifier = Modifier
) {
    Card(
        modifier = modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.surface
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
                    text = prediction.riskType.name.replace("_", " "),
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = FontWeight.Medium,
                    color = MaterialTheme.colorScheme.onSurface
                )
                
                val severityColor = when (prediction.severity) {
                    Severity.LOW -> Color(0xFF4CAF50)
                    Severity.MEDIUM -> Color(0xFFFF9800)
                    Severity.HIGH -> Color(0xFFF44336)
                    Severity.CRITICAL -> Color(0xFF9C27B0)
                }
                
                Text(
                    text = "${(prediction.probability * 100).toInt()}%",
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = FontWeight.Bold,
                    color = severityColor
                )
            }
            
            Spacer(modifier = Modifier.height(4.dp))
            
            Text(
                text = "Timeframe: ${prediction.timeframe.name.replace("_", " ")}",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
            )
            
            Spacer(modifier = Modifier.height(8.dp))
            
            Text(
                text = "Recommendations:",
                style = MaterialTheme.typography.labelMedium,
                fontWeight = FontWeight.Medium,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            prediction.recommendations.take(2).forEach { recommendation ->
                Text(
                    text = "• $recommendation",
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.8f)
                )
            }
        }
    }
}

@Composable
fun PersonalizedRecommendationsCard(
    recommendations: List<HealthRecommendation>,
    modifier: Modifier = Modifier
) {
    Card(
        modifier = modifier
            .fillMaxWidth()
            .padding(16.dp),
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.secondaryContainer
        ),
        elevation = CardDefaults.cardElevation(defaultElevation = 4.dp),
        shape = RoundedCornerShape(16.dp)
    ) {
        Column(
            modifier = Modifier.padding(20.dp)
        ) {
            Text(
                text = "🎯 Personalized Recommendations",
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSecondaryContainer
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            recommendations.forEach { recommendation ->
                RecommendationItem(recommendation = recommendation)
                Spacer(modifier = Modifier.height(12.dp))
            }
        }
    }
}

@Composable
private fun RecommendationItem(
    recommendation: HealthRecommendation,
    modifier: Modifier = Modifier
) {
    Card(
        modifier = modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.surface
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
                    text = recommendation.title,
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = FontWeight.Medium,
                    color = MaterialTheme.colorScheme.onSurface
                )
                
                val priorityColor = when (recommendation.priority) {
                    Priority.LOW -> Color(0xFF4CAF50)
                    Priority.MEDIUM -> Color(0xFFFF9800)
                    Priority.HIGH -> Color(0xFFF44336)
                    Priority.URGENT -> Color(0xFF9C27B0)
                }
                
                Text(
                    text = recommendation.priority.name,
                    style = MaterialTheme.typography.labelSmall,
                    fontWeight = FontWeight.Bold,
                    color = priorityColor
                )
            }
            
            Spacer(modifier = Modifier.height(4.dp))
            
            Text(
                text = recommendation.description,
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.8f)
            )
            
            Spacer(modifier = Modifier.height(8.dp))
            
            Row(
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(
                    text = "Estimated Impact: ${(recommendation.estimatedImpact * 100).toInt()}%",
                    style = MaterialTheme.typography.labelSmall,
                    color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
                )
                
                Spacer(modifier = Modifier.weight(1f))
                
                if (recommendation.actionable) {
                    Text(
                        text = "Actionable",
                        style = MaterialTheme.typography.labelSmall,
                        fontWeight = FontWeight.Bold,
                        color = Color(0xFF4CAF50)
                    )
                }
            }
        }
    }
}

private fun String.capitalize(): String {
    return this.replaceFirstChar { if (it.isLowerCase()) it.titlecase() else it.toString() }
} 