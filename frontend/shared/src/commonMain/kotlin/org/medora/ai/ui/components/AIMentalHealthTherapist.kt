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
fun AIMentalHealthTherapist(
    viewModel: MainViewModel,
    onCrisisDetected: (CrisisAlert) -> Unit,
    onSessionComplete: (TherapySession) -> Unit,
    modifier: Modifier = Modifier
) {
    var currentSession by remember { mutableStateOf<TherapySession?>(null) }
    var sessionHistory by remember { mutableStateOf<List<TherapySession>>(emptyList()) }
    var currentMood by remember { mutableStateOf<MoodAssessment?>(null) }
    var crisisLevel by remember { mutableStateOf<CrisisLevel>(CrisisLevel.NONE) }
    var isSessionActive by remember { mutableStateOf(false) }
    var selectedTherapyType by remember { mutableStateOf<TherapyType?>(null) }
    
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
                            text = "🧠 AI Mental Health Therapist",
                            style = MaterialTheme.typography.headlineMedium,
                            fontWeight = FontWeight.Bold,
                            color = Color.White
                        )
                        
                        Spacer(modifier = Modifier.height(8.dp))
                        
                        Text(
                            text = "Evidence-Based Therapy & Crisis Support",
                            style = MaterialTheme.typography.bodyMedium,
                            color = Color.White.copy(alpha = 0.9f)
                        )
                    }
                }
            }
        }
        
        item {
            // Crisis alert (if detected)
            if (crisisLevel != CrisisLevel.NONE) {
                CrisisAlertCard(
                    crisisLevel = crisisLevel,
                    onCrisisHandled = { crisisLevel = CrisisLevel.NONE }
                )
            }
        }
        
        item {
            // Mood assessment
            MoodAssessmentCard(
                currentMood = currentMood,
                onMoodAssessed = { mood ->
                    currentMood = mood
                    // Check for crisis indicators
                    if (mood.severity >= 8) {
                        crisisLevel = CrisisLevel.HIGH
                        onCrisisDetected(CrisisAlert(
                            level = CrisisLevel.HIGH,
                            message = "High distress level detected. Immediate support recommended.",
                            timestamp = Clock.System.now()
                        ))
                    }
                }
            )
        }
        
        item {
            // Therapy type selection
            TherapyTypeSelector(
                selectedTherapyType = selectedTherapyType,
                onTherapyTypeSelected = { selectedTherapyType = it }
            )
        }
        
        item {
            // Session control
            SessionControlCard(
                isSessionActive = isSessionActive,
                selectedTherapyType = selectedTherapyType,
                onStartSession = { therapyType ->
                    isSessionActive = true
                    currentSession = TherapySession(
                        type = therapyType,
                        startTime = Clock.System.now(),
                        mood = currentMood
                    )
                },
                onEndSession = {
                    isSessionActive = false
                    currentSession?.let { session ->
                        val completedSession = session.copy(
                            endTime = Clock.System.now(),
                            completed = true
                        )
                        sessionHistory = sessionHistory + completedSession
                        onSessionComplete(completedSession)
                        currentSession = null
                    }
                }
            )
        }
        
        item {
            // Current session
            currentSession?.let { session ->
                CurrentSessionCard(
                    session = session,
                    isActive = isSessionActive
                )
            }
        }
        
        item {
            // Progress tracking
            if (sessionHistory.isNotEmpty()) {
                ProgressTrackingCard(sessions = sessionHistory)
            }
        }
        
        item {
            // Coping strategies
            CopingStrategiesCard(currentMood = currentMood)
        }
        
        item {
            // Resources and support
            ResourcesCard(crisisLevel = crisisLevel)
        }
    }
}

@Composable
fun CrisisAlertCard(
    crisisLevel: CrisisLevel,
    onCrisisHandled: () -> Unit,
    modifier: Modifier = Modifier
) {
    val backgroundColor = when (crisisLevel) {
        CrisisLevel.LOW -> Color(0xFFFFF3E0)
        CrisisLevel.MEDIUM -> Color(0xFFFFF8E1)
        CrisisLevel.HIGH -> Color(0xFFFFEBEE)
        CrisisLevel.CRITICAL -> Color(0xFFFFCDD2)
        CrisisLevel.NONE -> Color.Transparent
    }
    
    val borderColor = when (crisisLevel) {
        CrisisLevel.LOW -> Color(0xFFFF9800)
        CrisisLevel.MEDIUM -> Color(0xFFFFC107)
        CrisisLevel.HIGH -> Color(0xFFF44336)
        CrisisLevel.CRITICAL -> Color(0xFFD32F2F)
        CrisisLevel.NONE -> Color.Transparent
    }
    
    Card(
        modifier = modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(
            containerColor = backgroundColor
        ),
        border = androidx.compose.foundation.BorderStroke(
            3.dp,
            borderColor
        ),
        shape = RoundedCornerShape(16.dp)
    ) {
        Column(
            modifier = Modifier.padding(20.dp)
        ) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(
                    text = "🚨 Crisis Alert",
                    style = MaterialTheme.typography.titleLarge,
                    fontWeight = FontWeight.Bold,
                    color = MaterialTheme.colorScheme.onSurface
                )
                
                CrisisLevelChip(level = crisisLevel)
            }
            
            Spacer(modifier = Modifier.height(12.dp))
            
            Text(
                text = when (crisisLevel) {
                    CrisisLevel.LOW -> "Mild distress detected. Consider talking to someone you trust."
                    CrisisLevel.MEDIUM -> "Moderate distress detected. Professional support recommended."
                    CrisisLevel.HIGH -> "High distress detected. Immediate professional help recommended."
                    CrisisLevel.CRITICAL -> "Critical situation detected. Emergency services may be needed."
                    CrisisLevel.NONE -> ""
                },
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceEvenly
            ) {
                Button(
                    onClick = { /* TODO: Call emergency services */ },
                    colors = ButtonDefaults.buttonColors(
                        containerColor = Color(0xFFF44336)
                    )
                ) {
                    Text("Emergency Services")
                }
                
                Button(
                    onClick = onCrisisHandled,
                    colors = ButtonDefaults.buttonColors(
                        containerColor = MaterialTheme.colorScheme.primary
                    )
                ) {
                    Text("I'm Safe")
                }
            }
        }
    }
}

@Composable
fun CrisisLevelChip(
    level: CrisisLevel,
    modifier: Modifier = Modifier
) {
    val backgroundColor = when (level) {
        CrisisLevel.LOW -> Color(0xFFFF9800)
        CrisisLevel.MEDIUM -> Color(0xFFFFC107)
        CrisisLevel.HIGH -> Color(0xFFF44336)
        CrisisLevel.CRITICAL -> Color(0xFFD32F2F)
        CrisisLevel.NONE -> Color.Transparent
    }
    
    Card(
        modifier = modifier,
        colors = CardDefaults.cardColors(
            containerColor = backgroundColor
        ),
        shape = RoundedCornerShape(4.dp)
    ) {
        Text(
            text = level.name,
            modifier = Modifier.padding(horizontal = 8.dp, vertical = 4.dp),
            style = MaterialTheme.typography.bodySmall,
            fontWeight = FontWeight.Bold,
            color = Color.White
        )
    }
}

@Composable
fun MoodAssessmentCard(
    currentMood: MoodAssessment?,
    onMoodAssessed: (MoodAssessment) -> Unit,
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
                text = "How are you feeling today?",
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            // Mood scale
            MoodScaleSelector(
                currentMood = currentMood,
                onMoodSelected = { mood, severity ->
                    onMoodAssessed(MoodAssessment(
                        mood = mood,
                        severity = severity,
                        timestamp = Clock.System.now()
                    ))
                }
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            // Current mood display
            currentMood?.let { mood ->
                CurrentMoodDisplay(mood = mood)
            }
        }
    }
}

@Composable
fun MoodScaleSelector(
    currentMood: MoodAssessment?,
    onMoodSelected: (Mood, Int) -> Unit,
    modifier: Modifier = Modifier
) {
    Column(modifier = modifier.fillMaxWidth()) {
        Text(
            text = "Mood Scale (1-10)",
            style = MaterialTheme.typography.titleMedium,
            color = MaterialTheme.colorScheme.onSurface
        )
        
        Spacer(modifier = Modifier.height(8.dp))
        
        Slider(
            value = currentMood?.severity?.toFloat() ?: 5f,
            onValueChange = { severity ->
                val mood = when {
                    severity <= 2 -> Mood.VERY_SAD
                    severity <= 4 -> Mood.SAD
                    severity <= 6 -> Mood.NEUTRAL
                    severity <= 8 -> Mood.HAPPY
                    else -> Mood.VERY_HAPPY
                }
                onMoodSelected(mood, severity.toInt())
            },
            valueRange = 1f..10f,
            steps = 8
        )
        
        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.SpaceBetween
        ) {
            Text(
                text = "Very Sad",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
            )
            
            Text(
                text = "Very Happy",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
            )
        }
        
        Spacer(modifier = Modifier.height(8.dp))
        
        Text(
            text = "Current: ${currentMood?.severity ?: 5}/10",
            style = MaterialTheme.typography.bodyMedium,
            fontWeight = FontWeight.Medium,
            color = MaterialTheme.colorScheme.primary
        )
    }
}

@Composable
fun CurrentMoodDisplay(
    mood: MoodAssessment,
    modifier: Modifier = Modifier
) {
    val moodColor = when (mood.mood) {
        Mood.VERY_SAD -> Color(0xFFF44336)
        Mood.SAD -> Color(0xFFFF9800)
        Mood.NEUTRAL -> Color(0xFF2196F3)
        Mood.HAPPY -> Color(0xFF4CAF50)
        Mood.VERY_HAPPY -> Color(0xFF8BC34A)
    }
    
    Card(
        modifier = modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.surfaceVariant
        ),
        shape = RoundedCornerShape(8.dp)
    ) {
        Row(
            modifier = Modifier.padding(16.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Text(
                text = when (mood.mood) {
                    Mood.VERY_SAD -> "😢"
                    Mood.SAD -> "😔"
                    Mood.NEUTRAL -> "😐"
                    Mood.HAPPY -> "😊"
                    Mood.VERY_HAPPY -> "😄"
                },
                style = MaterialTheme.typography.headlineMedium
            )
            
            Spacer(modifier = Modifier.width(12.dp))
            
            Column {
                Text(
                    text = mood.mood.displayName,
                    style = MaterialTheme.typography.titleSmall,
                    fontWeight = FontWeight.Medium,
                    color = moodColor
                )
                
                Text(
                    text = "Severity: ${mood.severity}/10",
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
                )
            }
        }
    }
}

@Composable
fun TherapyTypeSelector(
    selectedTherapyType: TherapyType?,
    onTherapyTypeSelected: (TherapyType) -> Unit,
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
                text = "Therapy Types",
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            LazyColumn(
                verticalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                items(TherapyType.values()) { therapyType ->
                    TherapyTypeCard(
                        therapyType = therapyType,
                        isSelected = selectedTherapyType == therapyType,
                        onSelectionChanged = { onTherapyTypeSelected(therapyType) }
                    )
                }
            }
        }
    }
}

@Composable
fun TherapyTypeCard(
    therapyType: TherapyType,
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
                    text = therapyType.title,
                    style = MaterialTheme.typography.titleSmall,
                    fontWeight = FontWeight.Medium,
                    color = if (isSelected) Color.White else MaterialTheme.colorScheme.onSurface
                )
                
                Text(
                    text = therapyType.description,
                    style = MaterialTheme.typography.bodySmall,
                    color = if (isSelected) Color.White.copy(alpha = 0.8f) else MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
                )
            }
        }
    }
}

@Composable
fun SessionControlCard(
    isSessionActive: Boolean,
    selectedTherapyType: TherapyType?,
    onStartSession: (TherapyType) -> Unit,
    onEndSession: () -> Unit,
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
                text = "Session Control",
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            if (isSessionActive) {
                // Session in progress
                Column(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalAlignment = Alignment.CenterHorizontally
                ) {
                    CircularProgressIndicator(
                        color = MaterialTheme.colorScheme.primary
                    )
                    
                    Spacer(modifier = Modifier.height(16.dp))
                    
                    Text(
                        text = "Therapy Session Active",
                        style = MaterialTheme.typography.bodyLarge,
                        color = MaterialTheme.colorScheme.onSurface
                    )
                    
                    Text(
                        text = "Your AI therapist is here to support you",
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
                    )
                    
                    Spacer(modifier = Modifier.height(16.dp))
                    
                    Button(
                        onClick = onEndSession,
                        colors = ButtonDefaults.buttonColors(
                            containerColor = Color(0xFFF44336)
                        )
                    ) {
                        Text("End Session")
                    }
                }
            } else {
                // Session controls
                Column {
                    selectedTherapyType?.let { therapyType ->
                        Text(
                            text = "Selected: ${therapyType.title}",
                            style = MaterialTheme.typography.bodyMedium,
                            color = MaterialTheme.colorScheme.onSurface
                        )
                        
                        Spacer(modifier = Modifier.height(8.dp))
                        
                        Text(
                            text = therapyType.description,
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
                        )
                        
                        Spacer(modifier = Modifier.height(16.dp))
                    }
                    
                    Button(
                        onClick = { selectedTherapyType?.let { onStartSession(it) } },
                        enabled = selectedTherapyType != null,
                        modifier = Modifier.fillMaxWidth(),
                        colors = ButtonDefaults.buttonColors(
                            containerColor = MaterialTheme.colorScheme.primary
                        )
                    ) {
                        Text(
                            text = "Start Therapy Session",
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
fun CurrentSessionCard(
    session: TherapySession,
    isActive: Boolean,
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
                text = "Current Session",
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                SessionMetricCard(
                    title = "Type",
                    value = session.type.title,
                    color = MaterialTheme.colorScheme.primary
                )
                
                SessionMetricCard(
                    title = "Status",
                    value = if (isActive) "Active" else "Complete",
                    color = if (isActive) Color(0xFF4CAF50) else Color(0xFF9E9E9E)
                )
            }
            
            Spacer(modifier = Modifier.height(12.dp))
            
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                SessionMetricCard(
                    title = "Duration",
                    value = calculateSessionDuration(session.startTime),
                    color = Color(0xFF2196F3)
                )
                
                SessionMetricCard(
                    title = "Mood",
                    value = session.mood?.mood?.displayName ?: "N/A",
                    color = Color(0xFFFF9800)
                )
            }
        }
    }
}

@Composable
fun SessionMetricCard(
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
fun ProgressTrackingCard(
    sessions: List<TherapySession>,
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
                text = "📈 Progress Tracking",
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                ProgressMetricCard(
                    title = "Total Sessions",
                    value = sessions.size.toString(),
                    color = MaterialTheme.colorScheme.primary
                )
                
                ProgressMetricCard(
                    title = "This Week",
                    value = sessions.filter { 
                        // TODO: Filter by week
                        true 
                    }.size.toString(),
                    color = Color(0xFF4CAF50)
                )
            }
            
            Spacer(modifier = Modifier.height(12.dp))
            
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                ProgressMetricCard(
                    title = "Avg Duration",
                    value = "25 min",
                    color = Color(0xFF2196F3)
                )
                
                ProgressMetricCard(
                    title = "Mood Trend",
                    value = "Improving",
                    color = Color(0xFFFF9800)
                )
            }
            
            Spacer(modifier = Modifier.height(16.dp))
            
            // Recent sessions
            Text(
                text = "Recent Sessions",
                style = MaterialTheme.typography.titleMedium,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            Spacer(modifier = Modifier.height(8.dp))
            
            LazyColumn(
                verticalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                items(sessions.takeLast(3)) { session ->
                    SessionHistoryCard(session = session)
                }
            }
        }
    }
}

@Composable
fun ProgressMetricCard(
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
fun SessionHistoryCard(
    session: TherapySession,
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
        Row(
            modifier = Modifier.padding(12.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Text(
                text = "💬",
                style = MaterialTheme.typography.bodyLarge
            )
            
            Spacer(modifier = Modifier.width(8.dp))
            
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = session.type.title,
                    style = MaterialTheme.typography.titleSmall,
                    fontWeight = FontWeight.Medium,
                    color = MaterialTheme.colorScheme.onSurface
                )
                
                Text(
                    text = "Duration: ${calculateSessionDuration(session.startTime)}",
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
                )
            }
            
            Text(
                text = "✓",
                style = MaterialTheme.typography.bodyLarge,
                color = Color(0xFF4CAF50)
            )
        }
    }
}

@Composable
fun CopingStrategiesCard(
    currentMood: MoodAssessment?,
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
                text = "🛠️ Coping Strategies",
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            val strategies = generateCopingStrategies(currentMood)
            
            LazyColumn(
                verticalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                items(strategies) { strategy ->
                    CopingStrategyCard(strategy = strategy)
                }
            }
        }
    }
}

@Composable
fun CopingStrategyCard(
    strategy: CopingStrategy,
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
                    text = strategy.title,
                    style = MaterialTheme.typography.titleSmall,
                    fontWeight = FontWeight.Medium,
                    color = MaterialTheme.colorScheme.onSurface
                )
                
                Text(
                    text = strategy.duration,
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.primary
                )
            }
            
            Spacer(modifier = Modifier.height(4.dp))
            
            Text(
                text = strategy.description,
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
            )
        }
    }
}

@Composable
fun ResourcesCard(
    crisisLevel: CrisisLevel,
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
                text = "📞 Resources & Support",
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            LazyColumn(
                verticalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                items(getSupportResources(crisisLevel)) { resource ->
                    SupportResourceCard(resource = resource)
                }
            }
        }
    }
}

@Composable
fun SupportResourceCard(
    resource: SupportResource,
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
                    text = resource.name,
                    style = MaterialTheme.typography.titleSmall,
                    fontWeight = FontWeight.Medium,
                    color = MaterialTheme.colorScheme.onSurface
                )
                
                Text(
                    text = resource.availability,
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.primary
                )
            }
            
            Spacer(modifier = Modifier.height(4.dp))
            
            Text(
                text = resource.description,
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
            )
            
            if (resource.contact.isNotBlank()) {
                Spacer(modifier = Modifier.height(8.dp))
                
                Text(
                    text = "Contact: ${resource.contact}",
                    style = MaterialTheme.typography.bodySmall,
                    fontWeight = FontWeight.Medium,
                    color = MaterialTheme.colorScheme.primary
                )
            }
        }
    }
}

// Helper functions
fun calculateSessionDuration(startTime: kotlinx.datetime.Instant): String {
    // Calculate session duration
    return "25 min" // Simplified for demo
}

fun generateCopingStrategies(mood: MoodAssessment?): List<CopingStrategy> {
    return when (mood?.mood) {
        Mood.VERY_SAD, Mood.SAD -> listOf(
            CopingStrategy("Deep Breathing", "5 min", "Practice slow, deep breathing exercises"),
            CopingStrategy("Call a Friend", "15 min", "Reach out to someone you trust"),
            CopingStrategy("Gentle Exercise", "20 min", "Take a short walk or stretch"),
            CopingStrategy("Mindfulness", "10 min", "Focus on the present moment")
        )
        Mood.NEUTRAL -> listOf(
            CopingStrategy("Gratitude Journal", "10 min", "Write down three things you're grateful for"),
            CopingStrategy("Creative Activity", "30 min", "Draw, write, or engage in a hobby"),
            CopingStrategy("Nature Walk", "20 min", "Spend time outdoors")
        )
        else -> listOf(
            CopingStrategy("Maintain Momentum", "Continue positive activities"),
            CopingStrategy("Share Joy", "Connect with others"),
            CopingStrategy("Set Goals", "Plan for the future")
        )
    }
}

fun getSupportResources(crisisLevel: CrisisLevel): List<SupportResource> {
    return when (crisisLevel) {
        CrisisLevel.CRITICAL, CrisisLevel.HIGH -> listOf(
            SupportResource("Emergency Services", "24/7", "Immediate emergency support", "911"),
            SupportResource("Crisis Hotline", "24/7", "National suicide prevention lifeline", "988"),
            SupportResource("Local Hospital", "24/7", "Emergency mental health care", "Check local directory")
        )
        CrisisLevel.MEDIUM -> listOf(
            SupportResource("Crisis Hotline", "24/7", "Professional crisis support", "988"),
            SupportResource("Mental Health Professional", "Business hours", "Schedule an appointment", "Contact your provider"),
            SupportResource("Support Group", "Weekly", "Peer support and understanding", "Check local listings")
        )
        else -> listOf(
            SupportResource("Mental Health Professional", "Business hours", "Professional therapy and support", "Contact your provider"),
            SupportResource("Support Group", "Weekly", "Peer support and understanding", "Check local listings"),
            SupportResource("Self-Help Resources", "24/7", "Online resources and tools", "Various apps and websites")
        )
    }
}

// Data classes
data class MoodAssessment(
    val mood: Mood,
    val severity: Int,
    val timestamp: kotlinx.datetime.Instant
)

data class TherapySession(
    val type: TherapyType,
    val startTime: kotlinx.datetime.Instant,
    val endTime: kotlinx.datetime.Instant? = null,
    val mood: MoodAssessment? = null,
    val completed: Boolean = false
)

data class CrisisAlert(
    val level: CrisisLevel,
    val message: String,
    val timestamp: kotlinx.datetime.Instant
)

data class CopingStrategy(
    val title: String,
    val duration: String,
    val description: String
)

data class SupportResource(
    val name: String,
    val availability: String,
    val description: String,
    val contact: String
)

enum class Mood(val displayName: String) {
    VERY_SAD("Very Sad"),
    SAD("Sad"),
    NEUTRAL("Neutral"),
    HAPPY("Happy"),
    VERY_HAPPY("Very Happy")
}

enum class CrisisLevel {
    NONE, LOW, MEDIUM, HIGH, CRITICAL
}

enum class TherapyType(val title: String, val description: String) {
    CBT("Cognitive Behavioral Therapy", "Identify and change negative thought patterns"),
    MINDFULNESS("Mindfulness Therapy", "Focus on present moment awareness"),
    DIALECTICAL("Dialectical Behavior Therapy", "Learn emotional regulation skills"),
    SUPPORTIVE("Supportive Therapy", "General emotional support and guidance")
} 