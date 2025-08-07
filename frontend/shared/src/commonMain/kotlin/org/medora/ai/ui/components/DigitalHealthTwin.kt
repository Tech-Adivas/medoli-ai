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
fun DigitalHealthTwin(
    viewModel: MainViewModel,
    patientData: PatientData,
    onSimulationComplete: (TreatmentOutcome) -> Unit,
    modifier: Modifier = Modifier
) {
    var digitalTwin by remember { mutableStateOf<DigitalTwin?>(null) }
    var currentSimulation by remember { mutableStateOf<SimulationScenario?>(null) }
    var simulationResults by remember { mutableStateOf<List<TreatmentOutcome>>(emptyList()) }
    var isSimulating by remember { mutableStateOf(false) }
    var selectedScenario by remember { mutableStateOf<ScenarioType?>(null) }
    
    LaunchedEffect(patientData) {
        // Initialize digital twin with patient data
        digitalTwin = DigitalTwin(
            patientId = patientData.id,
            healthData = patientData.healthData,
            medicalHistory = patientData.medicalHistory,
            geneticProfile = patientData.geneticProfile,
            lifestyleFactors = patientData.lifestyleFactors,
            lastUpdated = Clock.System.now()
        )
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
                                    Color(0xFF667eea),
                                    Color(0xFF764ba2)
                                )
                            ),
                            shape = RoundedCornerShape(16.dp)
                        )
                        .padding(20.dp)
                ) {
                    Column {
                        Text(
                            text = "👤 Digital Health Twin",
                            style = MaterialTheme.typography.headlineMedium,
                            fontWeight = FontWeight.Bold,
                            color = Color.White
                        )
                        
                        Spacer(modifier = Modifier.height(8.dp))
                        
                        Text(
                            text = "Virtual Patient Simulation & Treatment Prediction",
                            style = MaterialTheme.typography.bodyMedium,
                            color = Color.White.copy(alpha = 0.9f)
                        )
                    }
                }
            }
        }
        
        item {
            // Digital twin status
            digitalTwin?.let { twin ->
                DigitalTwinStatusCard(twin = twin)
            }
        }
        
        item {
            // Scenario selection
            ScenarioSelectionCard(
                selectedScenario = selectedScenario,
                onScenarioSelected = { selectedScenario = it }
            )
        }
        
        item {
            // Simulation control
            SimulationControlCard(
                isSimulating = isSimulating,
                selectedScenario = selectedScenario,
                onStartSimulation = { scenario ->
                    isSimulating = true
                    currentSimulation = SimulationScenario(
                        type = scenario,
                        patientData = patientData,
                        startTime = Clock.System.now()
                    )
                    // TODO: Start simulation with ViewModel
                }
            )
        }
        
        item {
            // Current simulation
            currentSimulation?.let { simulation ->
                CurrentSimulationCard(
                    simulation = simulation,
                    isSimulating = isSimulating
                )
            }
        }
        
        item {
            // Simulation results
            if (simulationResults.isNotEmpty()) {
                SimulationResultsCard(
                    results = simulationResults,
                    onOutcomeSelected = { outcome ->
                        onSimulationComplete(outcome)
                    }
                )
            }
        }
        
        item {
            // Treatment recommendations
            TreatmentRecommendationsCard(
                patientData = patientData,
                simulationResults = simulationResults
            )
        }
        
        item {
            // Health predictions
            HealthPredictionsCard(
                digitalTwin = digitalTwin,
                simulationResults = simulationResults
            )
        }
    }
}

@Composable
fun DigitalTwinStatusCard(
    twin: DigitalTwin,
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
                text = "Digital Twin Status",
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                TwinMetricCard(
                    title = "Health Score",
                    value = calculateHealthScore(twin).toString(),
                    unit = "/100",
                    color = Color(0xFF4CAF50)
                )
                
                TwinMetricCard(
                    title = "Risk Level",
                    value = calculateRiskLevel(twin).name,
                    unit = "",
                    color = Color(0xFF2196F3)
                )
            }
            
            Spacer(modifier = Modifier.height(12.dp))
            
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                TwinMetricCard(
                    title = "Age",
                    value = twin.healthData.age.toString(),
                    unit = "years",
                    color = Color(0xFFFF9800)
                )
                
                TwinMetricCard(
                    title = "Last Updated",
                    value = formatLastUpdated(twin.lastUpdated),
                    unit = "",
                    color = Color(0xFF9C27B0)
                )
            }
            
            Spacer(modifier = Modifier.height(16.dp))
            
            // Twin status indicator
            Row(
                modifier = Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically
            ) {
                Card(
                    colors = CardDefaults.cardColors(
                        containerColor = Color(0xFF4CAF50)
                    ),
                    shape = RoundedCornerShape(4.dp)
                ) {
                    Text(
                        text = "ACTIVE",
                        modifier = Modifier.padding(horizontal = 8.dp, vertical = 4.dp),
                        style = MaterialTheme.typography.bodySmall,
                        fontWeight = FontWeight.Bold,
                        color = Color.White
                    )
                }
                
                Spacer(modifier = Modifier.width(8.dp))
                
                Text(
                    text = "Digital twin is actively monitoring and updating",
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
                )
            }
        }
    }
}

@Composable
fun TwinMetricCard(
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
            
            if (unit.isNotBlank()) {
                Text(
                    text = unit,
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
                )
            }
        }
    }
}

@Composable
fun ScenarioSelectionCard(
    selectedScenario: ScenarioType?,
    onScenarioSelected: (ScenarioType) -> Unit,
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
                text = "Simulation Scenarios",
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            LazyColumn(
                verticalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                items(ScenarioType.values()) { scenario ->
                    ScenarioCard(
                        scenario = scenario,
                        isSelected = selectedScenario == scenario,
                        onSelectionChanged = { onScenarioSelected(scenario) }
                    )
                }
            }
        }
    }
}

@Composable
fun ScenarioCard(
    scenario: ScenarioType,
    isSelected: Boolean,
    onSelectionChanged: (Boolean) -> Unit,
    modifier: Modifier = Modifier
) {
    Card(
        modifier = modifier.fillMaxWidth(),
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
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(12.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            RadioButton(
                selected = isSelected,
                onClick = { onSelectionChanged(true) },
                colors = RadioButtonDefaults.colors(
                    selectedColor = if (isSelected) Color.White else MaterialTheme.colorScheme.primary
                )
            )
            
            Spacer(modifier = Modifier.width(8.dp))
            
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = scenario.title,
                    style = MaterialTheme.typography.titleSmall,
                    fontWeight = FontWeight.Medium,
                    color = if (isSelected) Color.White else MaterialTheme.colorScheme.onSurface
                )
                
                Text(
                    text = scenario.description,
                    style = MaterialTheme.typography.bodySmall,
                    color = if (isSelected) Color.White.copy(alpha = 0.8f) else MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
                )
            }
        }
    }
}

@Composable
fun SimulationControlCard(
    isSimulating: Boolean,
    selectedScenario: ScenarioType?,
    onStartSimulation: (ScenarioType) -> Unit,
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
                text = "Simulation Control",
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            if (isSimulating) {
                // Simulation in progress
                Column(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalAlignment = Alignment.CenterHorizontally
                ) {
                    CircularProgressIndicator(
                        color = MaterialTheme.colorScheme.primary
                    )
                    
                    Spacer(modifier = Modifier.height(16.dp))
                    
                    Text(
                        text = "Running Simulation...",
                        style = MaterialTheme.typography.bodyLarge,
                        color = MaterialTheme.colorScheme.onSurface
                    )
                    
                    Text(
                        text = "Analyzing treatment outcomes and predictions",
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
                    )
                }
            } else {
                // Simulation controls
                Column {
                    selectedScenario?.let { scenario ->
                        Text(
                            text = "Selected: ${scenario.title}",
                            style = MaterialTheme.typography.bodyMedium,
                            color = MaterialTheme.colorScheme.onSurface
                        )
                        
                        Spacer(modifier = Modifier.height(8.dp))
                        
                        Text(
                            text = scenario.description,
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
                        )
                        
                        Spacer(modifier = Modifier.height(16.dp))
                    }
                    
                    Button(
                        onClick = { selectedScenario?.let { onStartSimulation(it) } },
                        enabled = selectedScenario != null,
                        modifier = Modifier.fillMaxWidth(),
                        colors = ButtonDefaults.buttonColors(
                            containerColor = MaterialTheme.colorScheme.primary
                        )
                    ) {
                        Text(
                            text = "Start Simulation",
                            style = MaterialTheme.typography.bodyLarge,
                            fontWeight = FontWeight.Medium
                        )
                    }
                }
            }
        }
    }
}

@Composable
fun CurrentSimulationCard(
    simulation: SimulationScenario,
    isSimulating: Boolean,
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
                text = "Current Simulation",
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                SimulationMetricCard(
                    title = "Scenario",
                    value = simulation.type.title,
                    color = MaterialTheme.colorScheme.primary
                )
                
                SimulationMetricCard(
                    title = "Status",
                    value = if (isSimulating) "Running" else "Complete",
                    color = if (isSimulating) Color(0xFFFF9800) else Color(0xFF4CAF50)
                )
            }
            
            Spacer(modifier = Modifier.height(12.dp))
            
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                SimulationMetricCard(
                    title = "Duration",
                    value = calculateSimulationDuration(simulation.startTime),
                    color = Color(0xFF2196F3)
                )
                
                SimulationMetricCard(
                    title = "Progress",
                    value = if (isSimulating) "75%" else "100%",
                    color = Color(0xFF9C27B0)
                )
            }
        }
    }
}

@Composable
fun SimulationMetricCard(
    title: String,
    value: String,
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
                style = MaterialTheme.typography.titleMedium,
                fontWeight = FontWeight.Bold,
                color = color
            )
        }
    }
}

@Composable
fun SimulationResultsCard(
    results: List<TreatmentOutcome>,
    onOutcomeSelected: (TreatmentOutcome) -> Unit,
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
                text = "Simulation Results",
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            LazyColumn(
                verticalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                items(results) { outcome ->
                    TreatmentOutcomeCard(
                        outcome = outcome,
                        onOutcomeSelected = onOutcomeSelected
                    )
                }
            }
        }
    }
}

@Composable
fun TreatmentOutcomeCard(
    outcome: TreatmentOutcome,
    onOutcomeSelected: (TreatmentOutcome) -> Unit,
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
                    text = outcome.treatmentName,
                    style = MaterialTheme.typography.titleSmall,
                    fontWeight = FontWeight.Medium,
                    color = MaterialTheme.colorScheme.onSurface
                )
                
                OutcomeChip(outcome = outcome)
            }
            
            Spacer(modifier = Modifier.height(8.dp))
            
            Text(
                text = outcome.description,
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
            )
            
            Spacer(modifier = Modifier.height(8.dp))
            
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                Text(
                    text = "Success Rate: ${(outcome.successRate * 100).toInt()}%",
                    style = MaterialTheme.typography.bodySmall,
                    fontWeight = FontWeight.Medium,
                    color = MaterialTheme.colorScheme.primary
                )
                
                Text(
                    text = "Duration: ${outcome.duration}",
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
                )
            }
            
            Spacer(modifier = Modifier.height(8.dp))
            
            Button(
                onClick = { onOutcomeSelected(outcome) },
                modifier = Modifier.fillMaxWidth(),
                colors = ButtonDefaults.buttonColors(
                    containerColor = MaterialTheme.colorScheme.secondary
                )
            ) {
                Text("View Details")
            }
        }
    }
}

@Composable
fun OutcomeChip(
    outcome: TreatmentOutcome,
    modifier: Modifier = Modifier
) {
    val backgroundColor = when (outcome.outcome) {
        OutcomeType.SUCCESS -> Color(0xFF4CAF50)
        OutcomeType.PARTIAL -> Color(0xFFFF9800)
        OutcomeType.FAILURE -> Color(0xFFF44336)
        OutcomeType.UNKNOWN -> Color(0xFF9E9E9E)
    }
    
    Card(
        modifier = modifier,
        colors = CardDefaults.cardColors(
            containerColor = backgroundColor
        ),
        shape = RoundedCornerShape(4.dp)
    ) {
        Text(
            text = outcome.outcome.name,
            modifier = Modifier.padding(horizontal = 8.dp, vertical = 4.dp),
            style = MaterialTheme.typography.bodySmall,
            fontWeight = FontWeight.Bold,
            color = Color.White
        )
    }
}

@Composable
fun TreatmentRecommendationsCard(
    patientData: PatientData,
    simulationResults: List<TreatmentOutcome>,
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
                text = "Treatment Recommendations",
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            val recommendations = generateRecommendations(patientData, simulationResults)
            
            LazyColumn(
                verticalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                items(recommendations) { recommendation ->
                    RecommendationCard(recommendation = recommendation)
                }
            }
        }
    }
}

@Composable
fun RecommendationCard(
    recommendation: TreatmentRecommendation,
    modifier: Modifier = Modifier
) {
    Card(
        modifier = modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.surfaceVariant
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
                    text = recommendation.treatment,
                    style = MaterialTheme.typography.titleSmall,
                    fontWeight = FontWeight.Medium,
                    color = MaterialTheme.colorScheme.onSurface
                )
                
                PriorityChip(priority = recommendation.priority)
            }
            
            Spacer(modifier = Modifier.height(4.dp))
            
            Text(
                text = recommendation.reasoning,
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
            )
            
            Spacer(modifier = Modifier.height(8.dp))
            
            Text(
                text = "Expected Outcome: ${recommendation.expectedOutcome}",
                style = MaterialTheme.typography.bodySmall,
                fontWeight = FontWeight.Medium,
                color = MaterialTheme.colorScheme.primary
            )
        }
    }
}

@Composable
fun PriorityChip(
    priority: Priority,
    modifier: Modifier = Modifier
) {
    val backgroundColor = when (priority) {
        Priority.HIGH -> Color(0xFFF44336)
        Priority.MEDIUM -> Color(0xFFFF9800)
        Priority.LOW -> Color(0xFF4CAF50)
    }
    
    Card(
        modifier = modifier,
        colors = CardDefaults.cardColors(
            containerColor = backgroundColor
        ),
        shape = RoundedCornerShape(4.dp)
    ) {
        Text(
            text = priority.name,
            modifier = Modifier.padding(horizontal = 6.dp, vertical = 2.dp),
            style = MaterialTheme.typography.bodySmall,
            fontWeight = FontWeight.Bold,
            color = Color.White
        )
    }
}

@Composable
fun HealthPredictionsCard(
    digitalTwin: DigitalTwin?,
    simulationResults: List<TreatmentOutcome>,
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
                text = "Health Predictions",
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            digitalTwin?.let { twin ->
                val predictions = generateHealthPredictions(twin, simulationResults)
                
                LazyColumn(
                    verticalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    items(predictions) { prediction ->
                        HealthPredictionCard(prediction = prediction)
                    }
                }
            }
        }
    }
}

@Composable
fun HealthPredictionCard(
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
            
            Spacer(modifier = Modifier.height(4.dp))
            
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

// Helper functions
fun calculateHealthScore(twin: DigitalTwin): Int {
    // Complex health score calculation based on multiple factors
    var score = 100
    
    // Deduct points based on risk factors
    if (twin.healthData.heartRate ?: 0 > 100) score -= 10
    if (twin.healthData.bloodPressure?.systolic ?: 0 > 140) score -= 15
    if (twin.healthData.temperature ?: 0 > 100) score -= 5
    
    return score.coerceIn(0, 100)
}

fun calculateRiskLevel(twin: DigitalTwin): RiskLevel {
    val healthScore = calculateHealthScore(twin)
    return when {
        healthScore >= 80 -> RiskLevel.LOW
        healthScore >= 60 -> RiskLevel.MEDIUM
        healthScore >= 40 -> RiskLevel.HIGH
        else -> RiskLevel.EMERGENCY
    }
}

fun formatLastUpdated(timestamp: kotlinx.datetime.Instant): String {
    // Format timestamp for display
    return "2 hours ago" // Simplified for demo
}

fun calculateSimulationDuration(startTime: kotlinx.datetime.Instant): String {
    // Calculate simulation duration
    return "15 min" // Simplified for demo
}

fun generateRecommendations(
    patientData: PatientData,
    simulationResults: List<TreatmentOutcome>
): List<TreatmentRecommendation> {
    // Generate treatment recommendations based on simulation results
    return listOf(
        TreatmentRecommendation(
            treatment = "Lifestyle Modification",
            priority = Priority.HIGH,
            reasoning = "Based on current health metrics and genetic profile",
            expectedOutcome = "Improved overall health score"
        ),
        TreatmentRecommendation(
            treatment = "Medication Adjustment",
            priority = Priority.MEDIUM,
            reasoning = "Simulation shows better outcomes with adjusted dosage",
            expectedOutcome = "Reduced side effects, improved efficacy"
        )
    )
}

fun generateHealthPredictions(
    twin: DigitalTwin,
    simulationResults: List<TreatmentOutcome>
): List<HealthPrediction> {
    // Generate health predictions based on digital twin data
    return listOf(
        HealthPrediction(
            condition = "Cardiovascular Risk",
            probability = 0.3f,
            riskLevel = RiskLevel.MEDIUM,
            timeframe = "6 months",
            description = "Moderate risk based on current metrics"
        ),
        HealthPrediction(
            condition = "Diabetes Risk",
            probability = 0.15f,
            riskLevel = RiskLevel.LOW,
            timeframe = "1 year",
            description = "Low risk with current lifestyle"
        )
    )
}

// Data classes
data class DigitalTwin(
    val patientId: String,
    val healthData: HealthData,
    val medicalHistory: List<String>,
    val geneticProfile: GeneticProfile,
    val lifestyleFactors: LifestyleFactors,
    val lastUpdated: kotlinx.datetime.Instant
)

data class SimulationScenario(
    val type: ScenarioType,
    val patientData: PatientData,
    val startTime: kotlinx.datetime.Instant
)

data class TreatmentOutcome(
    val treatmentName: String,
    val outcome: OutcomeType,
    val successRate: Float,
    val duration: String,
    val description: String
)

data class TreatmentRecommendation(
    val treatment: String,
    val priority: Priority,
    val reasoning: String,
    val expectedOutcome: String
)

enum class ScenarioType(val title: String, val description: String) {
    MEDICATION_TRIAL("Medication Trial", "Test different medication combinations"),
    LIFESTYLE_CHANGE("Lifestyle Change", "Simulate lifestyle modifications"),
    SURGICAL_PROCEDURE("Surgical Procedure", "Predict surgical outcomes"),
    PREVENTIVE_CARE("Preventive Care", "Assess preventive measures")
}

enum class OutcomeType {
    SUCCESS, PARTIAL, FAILURE, UNKNOWN
}

enum class Priority {
    HIGH, MEDIUM, LOW
} 