package org.medora.ai.ui.components

import androidx.compose.foundation.background
import androidx.compose.foundation.border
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

@Composable
fun EnhancedSymptomAnalysis(
    viewModel: MainViewModel,
    onAnalysisComplete: (SymptomAnalysisResult) -> Unit,
    enableVoiceInput: Boolean = true,
    enableImageUpload: Boolean = true,
    modifier: Modifier = Modifier
) {
    var currentStep by remember { mutableStateOf(0) }
    var selectedSymptoms by remember { mutableStateOf(listOf<String>()) }
    var symptomDetails by remember { mutableStateOf(SymptomDetails()) }
    var additionalContext by remember { mutableStateOf(AdditionalContext()) }
    var isAnalyzing by remember { mutableStateOf(false) }
    var analysisResult by remember { mutableStateOf<SymptomAnalysisResult?>(null) }
    
    val totalSteps = 4
    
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
                            text = "🔍 Enhanced Symptom Analysis",
                            style = MaterialTheme.typography.headlineMedium,
                            fontWeight = FontWeight.Bold,
                            color = Color.White
                        )
                        
                        Spacer(modifier = Modifier.height(8.dp))
                        
                        Text(
                            text = "Step ${currentStep + 1} of $totalSteps",
                            style = MaterialTheme.typography.bodyMedium,
                            color = Color.White.copy(alpha = 0.8f)
                        )
                        
                        Spacer(modifier = Modifier.height(12.dp))
                        
                        // Progress indicator
                        LinearProgressIndicator(
                            progress = (currentStep + 1).toFloat() / totalSteps,
                            modifier = Modifier.fillMaxWidth(),
                            color = Color.White,
                            trackColor = Color.White.copy(alpha = 0.3f)
                        )
                    }
                }
            }
        }
        
        // Step content
        when (currentStep) {
            0 -> item { SymptomSelectionStep(selectedSymptoms, onSymptomsChanged = { selectedSymptoms = it }) }
            1 -> item { SymptomDetailsStep(symptomDetails, onDetailsChanged = { symptomDetails = it }) }
            2 -> item { AdditionalContextStep(additionalContext, onContextChanged = { additionalContext = it }) }
            3 -> item { 
                AnalysisStep(
                    selectedSymptoms = selectedSymptoms,
                    symptomDetails = symptomDetails,
                    additionalContext = additionalContext,
                    isAnalyzing = isAnalyzing,
                    analysisResult = analysisResult,
                    onAnalyze = {
                        isAnalyzing = true
                        viewModel.analyzeSymptoms(selectedSymptoms, "en")
                        // TODO: Handle analysis result
                    },
                    onComplete = { result ->
                        analysisResult = result
                        onAnalysisComplete(result)
                    }
                )
            }
        }
        
        // Navigation buttons
        item {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                if (currentStep > 0) {
                    Button(
                        onClick = { currentStep-- },
                        colors = ButtonDefaults.buttonColors(
                            containerColor = MaterialTheme.colorScheme.secondary
                        )
                    ) {
                        Text("Previous")
                    }
                } else {
                    Spacer(modifier = Modifier.width(80.dp))
                }
                
                if (currentStep < totalSteps - 1) {
                    Button(
                        onClick = { currentStep++ },
                        enabled = when (currentStep) {
                            0 -> selectedSymptoms.isNotEmpty()
                            1 -> symptomDetails.isValid()
                            2 -> true
                            else -> true
                        }
                    ) {
                        Text("Next")
                    }
                }
            }
        }
    }
}

@Composable
fun SymptomSelectionStep(
    selectedSymptoms: List<String>,
    onSymptomsChanged: (List<String>) -> Unit,
    modifier: Modifier = Modifier
) {
    val commonSymptoms = listOf(
        "Headache", "Fever", "Cough", "Fatigue", "Nausea", "Dizziness",
        "Chest Pain", "Shortness of Breath", "Abdominal Pain", "Joint Pain",
        "Rash", "Swelling", "Numbness", "Vision Problems", "Hearing Issues"
    )
    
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
                text = "Select Your Symptoms",
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            Text(
                text = "Choose all symptoms that apply to you:",
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            // Common symptoms grid
            LazyColumn(
                verticalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                items(commonSymptoms) { symptom ->
                    SymptomChip(
                        symptom = symptom,
                        isSelected = selectedSymptoms.contains(symptom),
                        onSelectionChanged = { isSelected ->
                            val newSelection = if (isSelected) {
                                selectedSymptoms + symptom
                            } else {
                                selectedSymptoms - symptom
                            }
                            onSymptomsChanged(newSelection)
                        }
                    )
                }
            }
            
            Spacer(modifier = Modifier.height(16.dp))
            
            // Custom symptom input
            CustomSymptomInput(
                onSymptomAdded = { customSymptom ->
                    if (customSymptom.isNotBlank() && !selectedSymptoms.contains(customSymptom)) {
                        onSymptomsChanged(selectedSymptoms + customSymptom)
                    }
                }
            )
        }
    }
}

@Composable
fun SymptomChip(
    symptom: String,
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
            Checkbox(
                checked = isSelected,
                onCheckedChange = onSelectionChanged,
                colors = CheckboxDefaults.colors(
                    checkedColor = if (isSelected) Color.White else MaterialTheme.colorScheme.primary
                )
            )
            
            Spacer(modifier = Modifier.width(8.dp))
            
            Text(
                text = symptom,
                style = MaterialTheme.typography.bodyMedium,
                color = if (isSelected) Color.White else MaterialTheme.colorScheme.onSurface
            )
        }
    }
}

@Composable
fun CustomSymptomInput(
    onSymptomAdded: (String) -> Unit,
    modifier: Modifier = Modifier
) {
    var customSymptom by remember { mutableStateOf("") }
    
    Row(
        modifier = modifier.fillMaxWidth(),
        verticalAlignment = Alignment.CenterVertically
    ) {
        OutlinedTextField(
            value = customSymptom,
            onValueChange = { customSymptom = it },
            label = { Text("Add custom symptom") },
            modifier = Modifier.weight(1f),
            singleLine = true
        )
        
        Spacer(modifier = Modifier.width(8.dp))
        
        Button(
            onClick = {
                onSymptomAdded(customSymptom)
                customSymptom = ""
            },
            enabled = customSymptom.isNotBlank()
        ) {
            Text("Add")
        }
    }
}

@Composable
fun SymptomDetailsStep(
    symptomDetails: SymptomDetails,
    onDetailsChanged: (SymptomDetails) -> Unit,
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
                text = "Symptom Details",
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            // Severity slider
            Text(
                text = "Overall Severity",
                style = MaterialTheme.typography.titleMedium,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            Spacer(modifier = Modifier.height(8.dp))
            
            SeveritySlider(
                severity = symptomDetails.severity,
                onSeverityChanged = { severity ->
                    onDetailsChanged(symptomDetails.copy(severity = severity))
                }
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            // Duration
            Text(
                text = "Duration",
                style = MaterialTheme.typography.titleMedium,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            Spacer(modifier = Modifier.height(8.dp))
            
            DurationSelector(
                duration = symptomDetails.duration,
                onDurationChanged = { duration ->
                    onDetailsChanged(symptomDetails.copy(duration = duration))
                }
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            // Frequency
            Text(
                text = "Frequency",
                style = MaterialTheme.typography.titleMedium,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            Spacer(modifier = Modifier.height(8.dp))
            
            FrequencySelector(
                frequency = symptomDetails.frequency,
                onFrequencyChanged = { frequency ->
                    onDetailsChanged(symptomDetails.copy(frequency = frequency))
                }
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            // Location
            Text(
                text = "Location",
                style = MaterialTheme.typography.titleMedium,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            Spacer(modifier = Modifier.height(8.dp))
            
            LocationSelector(
                location = symptomDetails.location,
                onLocationChanged = { location ->
                    onDetailsChanged(symptomDetails.copy(location = location))
                }
            )
        }
    }
}

@Composable
fun SeveritySlider(
    severity: Int,
    onSeverityChanged: (Int) -> Unit,
    modifier: Modifier = Modifier
) {
    Column(modifier = modifier.fillMaxWidth()) {
        Slider(
            value = severity.toFloat(),
            onValueChange = { onSeverityChanged(it.toInt()) },
            valueRange = 1f..10f,
            steps = 8
        )
        
        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.SpaceBetween
        ) {
            Text(
                text = "Mild",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
            )
            
            Text(
                text = "Severe",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
            )
        }
        
        Text(
            text = "Severity: $severity/10",
            style = MaterialTheme.typography.bodyMedium,
            fontWeight = FontWeight.Medium,
            color = MaterialTheme.colorScheme.primary
        )
    }
}

@Composable
fun DurationSelector(
    duration: String,
    onDurationChanged: (String) -> Unit,
    modifier: Modifier = Modifier
) {
    val durations = listOf(
        "Less than 1 hour",
        "1-6 hours",
        "6-24 hours",
        "1-3 days",
        "3-7 days",
        "1-2 weeks",
        "2-4 weeks",
        "More than 4 weeks"
    )
    
    LazyColumn(
        verticalArrangement = Arrangement.spacedBy(8.dp)
    ) {
        items(durations) { durationOption ->
            DurationChip(
                duration = durationOption,
                isSelected = duration == durationOption,
                onSelectionChanged = { onDurationChanged(durationOption) }
            )
        }
    }
}

@Composable
fun DurationChip(
    duration: String,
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
            
            Text(
                text = duration,
                style = MaterialTheme.typography.bodyMedium,
                color = if (isSelected) Color.White else MaterialTheme.colorScheme.onSurface
            )
        }
    }
}

@Composable
fun FrequencySelector(
    frequency: String,
    onFrequencyChanged: (String) -> Unit,
    modifier: Modifier = Modifier
) {
    val frequencies = listOf(
        "Once",
        "Occasionally",
        "Daily",
        "Multiple times per day",
        "Continuous"
    )
    
    LazyColumn(
        verticalArrangement = Arrangement.spacedBy(8.dp)
    ) {
        items(frequencies) { frequencyOption ->
            FrequencyChip(
                frequency = frequencyOption,
                isSelected = frequency == frequencyOption,
                onSelectionChanged = { onFrequencyChanged(frequencyOption) }
            )
        }
    }
}

@Composable
fun FrequencyChip(
    frequency: String,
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
            
            Text(
                text = frequency,
                style = MaterialTheme.typography.bodyMedium,
                color = if (isSelected) Color.White else MaterialTheme.colorScheme.onSurface
            )
        }
    }
}

@Composable
fun LocationSelector(
    location: String,
    onLocationChanged: (String) -> Unit,
    modifier: Modifier = Modifier
) {
    val locations = listOf(
        "Head", "Neck", "Chest", "Abdomen", "Back", "Arms", "Legs",
        "Hands", "Feet", "Full body", "Specific area"
    )
    
    LazyColumn(
        verticalArrangement = Arrangement.spacedBy(8.dp)
    ) {
        items(locations) { locationOption ->
            LocationChip(
                location = locationOption,
                isSelected = location == locationOption,
                onSelectionChanged = { onLocationChanged(locationOption) }
            )
        }
    }
}

@Composable
fun LocationChip(
    location: String,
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
            
            Text(
                text = location,
                style = MaterialTheme.typography.bodyMedium,
                color = if (isSelected) Color.White else MaterialTheme.colorScheme.onSurface
            )
        }
    }
}

@Composable
fun AdditionalContextStep(
    additionalContext: AdditionalContext,
    onContextChanged: (AdditionalContext) -> Unit,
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
                text = "Additional Context",
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            // Medical history
            Text(
                text = "Medical History",
                style = MaterialTheme.typography.titleMedium,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            Spacer(modifier = Modifier.height(8.dp))
            
            OutlinedTextField(
                value = additionalContext.medicalHistory,
                onValueChange = { medicalHistory ->
                    onContextChanged(additionalContext.copy(medicalHistory = medicalHistory))
                },
                label = { Text("Any relevant medical history") },
                modifier = Modifier.fillMaxWidth(),
                minLines = 3
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            // Current medications
            Text(
                text = "Current Medications",
                style = MaterialTheme.typography.titleMedium,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            Spacer(modifier = Modifier.height(8.dp))
            
            OutlinedTextField(
                value = additionalContext.currentMedications,
                onValueChange = { medications ->
                    onContextChanged(additionalContext.copy(currentMedications = medications))
                },
                label = { Text("List current medications") },
                modifier = Modifier.fillMaxWidth(),
                minLines = 2
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            // Lifestyle factors
            Text(
                text = "Lifestyle Factors",
                style = MaterialTheme.typography.titleMedium,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            Spacer(modifier = Modifier.height(8.dp))
            
            OutlinedTextField(
                value = additionalContext.lifestyleFactors,
                onValueChange = { factors ->
                    onContextChanged(additionalContext.copy(lifestyleFactors = factors))
                },
                label = { Text("Diet, exercise, stress, etc.") },
                modifier = Modifier.fillMaxWidth(),
                minLines = 2
            )
        }
    }
}

@Composable
fun AnalysisStep(
    selectedSymptoms: List<String>,
    symptomDetails: SymptomDetails,
    additionalContext: AdditionalContext,
    isAnalyzing: Boolean,
    analysisResult: SymptomAnalysisResult?,
    onAnalyze: () -> Unit,
    onComplete: (SymptomAnalysisResult) -> Unit,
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
                text = "AI Analysis",
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            if (isAnalyzing) {
                // Loading state
                Column(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalAlignment = Alignment.CenterHorizontally
                ) {
                    CircularProgressIndicator(
                        color = MaterialTheme.colorScheme.primary
                    )
                    
                    Spacer(modifier = Modifier.height(16.dp))
                    
                    Text(
                        text = "Analyzing your symptoms...",
                        style = MaterialTheme.typography.bodyLarge,
                        color = MaterialTheme.colorScheme.onSurface
                    )
                    
                    Text(
                        text = "This may take a few moments",
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
                    )
                }
            } else if (analysisResult != null) {
                // Analysis results
                AnalysisResults(
                    result = analysisResult,
                    onComplete = onComplete
                )
            } else {
                // Analysis summary and start button
                AnalysisSummary(
                    selectedSymptoms = selectedSymptoms,
                    symptomDetails = symptomDetails,
                    additionalContext = additionalContext,
                    onAnalyze = onAnalyze
                )
            }
        }
    }
}

@Composable
fun AnalysisSummary(
    selectedSymptoms: List<String>,
    symptomDetails: SymptomDetails,
    additionalContext: AdditionalContext,
    onAnalyze: () -> Unit,
    modifier: Modifier = Modifier
) {
    Column(modifier = modifier.fillMaxWidth()) {
        Text(
            text = "Analysis Summary",
            style = MaterialTheme.typography.titleMedium,
            color = MaterialTheme.colorScheme.onSurface
        )
        
        Spacer(modifier = Modifier.height(12.dp))
        
        Card(
            colors = CardDefaults.cardColors(
                containerColor = MaterialTheme.colorScheme.surfaceVariant
            ),
            shape = RoundedCornerShape(8.dp)
        ) {
            Column(
                modifier = Modifier.padding(16.dp)
            ) {
                Text(
                    text = "Symptoms: ${selectedSymptoms.joinToString(", ")}",
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurface
                )
                
                Spacer(modifier = Modifier.height(8.dp))
                
                Text(
                    text = "Severity: ${symptomDetails.severity}/10",
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurface
                )
                
                Spacer(modifier = Modifier.height(8.dp))
                
                Text(
                    text = "Duration: ${symptomDetails.duration}",
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurface
                )
                
                Spacer(modifier = Modifier.height(8.dp))
                
                Text(
                    text = "Frequency: ${symptomDetails.frequency}",
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurface
                )
                
                Spacer(modifier = Modifier.height(8.dp))
                
                Text(
                    text = "Location: ${symptomDetails.location}",
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurface
                )
            }
        }
        
        Spacer(modifier = Modifier.height(20.dp))
        
        Button(
            onClick = onAnalyze,
            modifier = Modifier.fillMaxWidth(),
            colors = ButtonDefaults.buttonColors(
                containerColor = MaterialTheme.colorScheme.primary
            )
        ) {
            Text(
                text = "Start AI Analysis",
                style = MaterialTheme.typography.bodyLarge,
                fontWeight = FontWeight.Medium
            )
        }
    }
}

@Composable
fun AnalysisResults(
    result: SymptomAnalysisResult,
    onComplete: (SymptomAnalysisResult) -> Unit,
    modifier: Modifier = Modifier
) {
    Column(modifier = modifier.fillMaxWidth()) {
        // Risk level
        Card(
            colors = CardDefaults.cardColors(
                containerColor = when (result.riskLevel) {
                    RiskLevel.LOW -> Color(0xFF4CAF50)
                    RiskLevel.MEDIUM -> Color(0xFFFF9800)
                    RiskLevel.HIGH -> Color(0xFFFF5722)
                    RiskLevel.EMERGENCY -> Color(0xFFF44336)
                }
            ),
            shape = RoundedCornerShape(8.dp)
        ) {
            Column(
                modifier = Modifier.padding(16.dp),
                horizontalAlignment = Alignment.CenterHorizontally
            ) {
                Text(
                    text = "Risk Level: ${result.riskLevel.name}",
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = FontWeight.Bold,
                    color = Color.White
                )
                
                Text(
                    text = result.riskDescription,
                    style = MaterialTheme.typography.bodyMedium,
                    color = Color.White.copy(alpha = 0.9f)
                )
            }
        }
        
        Spacer(modifier = Modifier.height(16.dp))
        
        // Possible conditions
        Text(
            text = "Possible Conditions",
            style = MaterialTheme.typography.titleMedium,
            color = MaterialTheme.colorScheme.onSurface
        )
        
        Spacer(modifier = Modifier.height(8.dp))
        
        LazyColumn(
            verticalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            items(result.possibleConditions) { condition ->
                ConditionCard(condition = condition)
            }
        }
        
        Spacer(modifier = Modifier.height(16.dp))
        
        // Recommendations
        Text(
            text = "Recommendations",
            style = MaterialTheme.typography.titleMedium,
            color = MaterialTheme.colorScheme.onSurface
        )
        
        Spacer(modifier = Modifier.height(8.dp))
        
        LazyColumn(
            verticalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            items(result.recommendations) { recommendation ->
                RecommendationCard(recommendation = recommendation)
            }
        }
        
        Spacer(modifier = Modifier.height(20.dp))
        
        Button(
            onClick = { onComplete(result) },
            modifier = Modifier.fillMaxWidth(),
            colors = ButtonDefaults.buttonColors(
                containerColor = MaterialTheme.colorScheme.primary
            )
        ) {
            Text(
                text = "Complete Analysis",
                style = MaterialTheme.typography.bodyLarge,
                fontWeight = FontWeight.Medium
            )
        }
    }
}

@Composable
fun ConditionCard(
    condition: PossibleCondition,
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
                    text = condition.name,
                    style = MaterialTheme.typography.titleSmall,
                    fontWeight = FontWeight.Medium,
                    color = MaterialTheme.colorScheme.onSurface
                )
                
                Text(
                    text = "${(condition.probability * 100).toInt()}%",
                    style = MaterialTheme.typography.bodyMedium,
                    fontWeight = FontWeight.Bold,
                    color = MaterialTheme.colorScheme.primary
                )
            }
            
            if (condition.description.isNotBlank()) {
                Spacer(modifier = Modifier.height(4.dp))
                
                Text(
                    text = condition.description,
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
                )
            }
        }
    }
}

@Composable
fun RecommendationCard(
    recommendation: String,
    modifier: Modifier = Modifier
) {
    Card(
        modifier = modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.surfaceVariant
        ),
        shape = RoundedCornerShape(8.dp)
    ) {
        Row(
            modifier = Modifier.padding(12.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Text(
                text = "💡",
                style = MaterialTheme.typography.bodyLarge
            )
            
            Spacer(modifier = Modifier.width(8.dp))
            
            Text(
                text = recommendation,
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurface
            )
        }
    }
}

// Data classes
data class SymptomDetails(
    val severity: Int = 5,
    val duration: String = "",
    val frequency: String = "",
    val location: String = ""
) {
    fun isValid(): Boolean {
        return duration.isNotBlank() && frequency.isNotBlank() && location.isNotBlank()
    }
}

data class AdditionalContext(
    val medicalHistory: String = "",
    val currentMedications: String = "",
    val lifestyleFactors: String = ""
)

data class SymptomAnalysisResult(
    val riskLevel: RiskLevel,
    val riskDescription: String,
    val possibleConditions: List<PossibleCondition>,
    val recommendations: List<String>,
    val aiInsights: String
)

data class PossibleCondition(
    val name: String,
    val probability: Float,
    val description: String
)

enum class RiskLevel {
    LOW, MEDIUM, HIGH, EMERGENCY
} 