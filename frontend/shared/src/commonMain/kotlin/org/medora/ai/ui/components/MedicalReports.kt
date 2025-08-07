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
fun MedicalReports(
    viewModel: MainViewModel,
    onReportGenerated: (MedicalReport) -> Unit,
    onReportShared: (MedicalReport) -> Unit,
    modifier: Modifier = Modifier
) {
    var currentReport by remember { mutableStateOf<MedicalReport?>(null) }
    var reportHistory by remember { mutableStateOf<List<MedicalReport>>(emptyList()) }
    var isRecording by remember { mutableStateOf(false) }
    var isGenerating by remember { mutableStateOf(false) }
    var selectedSpecialty by remember { mutableStateOf<MedicalSpecialty?>(null) }
    var reportType by remember { mutableStateOf<ReportType?>(null) }
    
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
                            text = "📋 Medical Reports",
                            style = MaterialTheme.typography.headlineMedium,
                            fontWeight = FontWeight.Bold,
                            color = Color.White
                        )
                        
                        Spacer(modifier = Modifier.height(8.dp))
                        
                        Text(
                            text = "AI-Powered Clinical Documentation",
                            style = MaterialTheme.typography.bodyMedium,
                            color = Color.White.copy(alpha = 0.9f)
                        )
                    }
                }
            }
        }
        
        item {
            // Report type selection
            ReportTypeSelector(
                selectedReportType = reportType,
                onReportTypeSelected = { reportType = it }
            )
        }
        
        item {
            // Specialty selection
            SpecialtySelector(
                selectedSpecialty = selectedSpecialty,
                onSpecialtySelected = { selectedSpecialty = it }
            )
        }
        
        item {
            // Voice recording interface
            VoiceRecordingInterface(
                isRecording = isRecording,
                onRecordingChanged = { isRecording = it },
                onVoiceTranscribed = { transcription ->
                    // Handle voice transcription
                }
            )
        }
        
        item {
            // Report generation control
            ReportGenerationControl(
                isGenerating = isGenerating,
                selectedReportType = reportType,
                selectedSpecialty = selectedSpecialty,
                onGenerateReport = { reportType, specialty ->
                    isGenerating = true
                    // TODO: Generate report with ViewModel
                    viewModel.generateMedicalReport(reportType, specialty)
                }
            )
        }
        
        item {
            // Current report
            currentReport?.let { report ->
                CurrentReportCard(
                    report = report,
                    onReportShared = onReportShared
                )
            }
        }
        
        item {
            // Report history
            if (reportHistory.isNotEmpty()) {
                ReportHistoryCard(
                    reports = reportHistory,
                    onReportSelected = { report ->
                        currentReport = report
                    }
                )
            }
        }
        
        item {
            // Template management
            TemplateManagementCard(
                selectedSpecialty = selectedSpecialty
            )
        }
    }
}

@Composable
fun ReportTypeSelector(
    selectedReportType: ReportType?,
    onReportTypeSelected: (ReportType) -> Unit,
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
                text = "Report Type",
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            LazyColumn(
                verticalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                items(ReportType.values()) { reportType ->
                    ReportTypeCard(
                        reportType = reportType,
                        isSelected = selectedReportType == reportType,
                        onSelectionChanged = { onReportTypeSelected(reportType) }
                    )
                }
            }
        }
    }
}

@Composable
fun ReportTypeCard(
    reportType: ReportType,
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
                    text = reportType.title,
                    style = MaterialTheme.typography.titleSmall,
                    fontWeight = FontWeight.Medium,
                    color = if (isSelected) Color.White else MaterialTheme.colorScheme.onSurface
                )
                
                Text(
                    text = reportType.description,
                    style = MaterialTheme.typography.bodySmall,
                    color = if (isSelected) Color.White.copy(alpha = 0.8f) else MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
                )
            }
        }
    }
}

@Composable
fun SpecialtySelector(
    selectedSpecialty: MedicalSpecialty?,
    onSpecialtySelected: (MedicalSpecialty) -> Unit,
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
                text = "Medical Specialty",
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            LazyColumn(
                verticalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                items(MedicalSpecialty.values()) { specialty ->
                    SpecialtyCard(
                        specialty = specialty,
                        isSelected = selectedSpecialty == specialty,
                        onSelectionChanged = { onSpecialtySelected(specialty) }
                    )
                }
            }
        }
    }
}

@Composable
fun SpecialtyCard(
    specialty: MedicalSpecialty,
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
                    text = specialty.title,
                    style = MaterialTheme.typography.titleSmall,
                    fontWeight = FontWeight.Medium,
                    color = if (isSelected) Color.White else MaterialTheme.colorScheme.onSurface
                )
                
                Text(
                    text = specialty.description,
                    style = MaterialTheme.typography.bodySmall,
                    color = if (isSelected) Color.White.copy(alpha = 0.8f) else MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
                )
            }
        }
    }
}

@Composable
fun VoiceRecordingInterface(
    isRecording: Boolean,
    onRecordingChanged: (Boolean) -> Unit,
    onVoiceTranscribed: (String) -> Unit,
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
                text = "🎤 Voice-to-Text Documentation",
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            if (isRecording) {
                // Recording in progress
                Column(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalAlignment = Alignment.CenterHorizontally
                ) {
                    CircularProgressIndicator(
                        color = Color(0xFFF44336)
                    )
                    
                    Spacer(modifier = Modifier.height(16.dp))
                    
                    Text(
                        text = "Recording...",
                        style = MaterialTheme.typography.bodyLarge,
                        color = Color(0xFFF44336)
                    )
                    
                    Text(
                        text = "Speak clearly into your device",
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
                    )
                    
                    Spacer(modifier = Modifier.height(16.dp))
                    
                    Button(
                        onClick = { onRecordingChanged(false) },
                        colors = ButtonDefaults.buttonColors(
                            containerColor = Color(0xFFF44336)
                        )
                    ) {
                        Text("Stop Recording")
                    }
                }
            } else {
                // Recording controls
                Column(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalAlignment = Alignment.CenterHorizontally
                ) {
                    Text(
                        text = "Tap to start voice recording for clinical notes",
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
                    )
                    
                    Spacer(modifier = Modifier.height(16.dp))
                    
                    Button(
                        onClick = { onRecordingChanged(true) },
                        modifier = Modifier.size(80.dp),
                        shape = RoundedCornerShape(40.dp),
                        colors = ButtonDefaults.buttonColors(
                            containerColor = MaterialTheme.colorScheme.primary
                        )
                    ) {
                        Text(
                            text = "🎤",
                            style = MaterialTheme.typography.headlineMedium
                        )
                    }
                    
                    Spacer(modifier = Modifier.height(8.dp))
                    
                    Text(
                        text = "Start Recording",
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
                    )
                }
            }
        }
    }
}

@Composable
fun ReportGenerationControl(
    isGenerating: Boolean,
    selectedReportType: ReportType?,
    selectedSpecialty: MedicalSpecialty?,
    onGenerateReport: (ReportType, MedicalSpecialty) -> Unit,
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
                text = "Report Generation",
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            if (isGenerating) {
                // Generation in progress
                Column(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalAlignment = Alignment.CenterHorizontally
                ) {
                    CircularProgressIndicator(
                        color = MaterialTheme.colorScheme.primary
                    )
                    
                    Spacer(modifier = Modifier.height(16.dp))
                    
                    Text(
                        text = "Generating Report...",
                        style = MaterialTheme.typography.bodyLarge,
                        color = MaterialTheme.colorScheme.onSurface
                    )
                    
                    Text(
                        text = "AI is creating your clinical documentation",
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
                    )
                }
            } else {
                // Generation controls
                Column {
                    selectedReportType?.let { reportType ->
                        selectedSpecialty?.let { specialty ->
                            Text(
                                text = "Selected: ${reportType.title} - ${specialty.title}",
                                style = MaterialTheme.typography.bodyMedium,
                                color = MaterialTheme.colorScheme.onSurface
                            )
                            
                            Spacer(modifier = Modifier.height(8.dp))
                            
                            Text(
                                text = "AI will generate a ${reportType.title.lowercase()} using ${specialty.title.lowercase()} templates",
                                style = MaterialTheme.typography.bodySmall,
                                color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
                            )
                            
                            Spacer(modifier = Modifier.height(16.dp))
                        }
                    }
                    
                    Button(
                        onClick = { 
                            selectedReportType?.let { reportType ->
                                selectedSpecialty?.let { specialty ->
                                    onGenerateReport(reportType, specialty)
                                }
                            }
                        },
                        enabled = selectedReportType != null && selectedSpecialty != null,
                        modifier = Modifier.fillMaxWidth(),
                        colors = ButtonDefaults.buttonColors(
                            containerColor = MaterialTheme.colorScheme.primary
                        )
                    ) {
                        Text(
                            text = "Generate AI Report",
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
fun CurrentReportCard(
    report: MedicalReport,
    onReportShared: (MedicalReport) -> Unit,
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
                text = "Current Report",
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            // Report metadata
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                ReportMetricCard(
                    title = "Type",
                    value = report.reportType.title,
                    color = MaterialTheme.colorScheme.primary
                )
                
                ReportMetricCard(
                    title = "Specialty",
                    value = report.specialty.title,
                    color = Color(0xFF4CAF50)
                )
            }
            
            Spacer(modifier = Modifier.height(12.dp))
            
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                ReportMetricCard(
                    title = "Generated",
                    value = formatTimestamp(report.generatedAt),
                    color = Color(0xFF2196F3)
                )
                
                ReportMetricCard(
                    title = "Status",
                    value = if (report.completed) "Complete" else "Draft",
                    color = if (report.completed) Color(0xFF4CAF50) else Color(0xFFFF9800)
                )
            }
            
            Spacer(modifier = Modifier.height(16.dp))
            
            // Report content preview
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
                        text = "Report Preview",
                        style = MaterialTheme.typography.titleSmall,
                        fontWeight = FontWeight.Medium,
                        color = MaterialTheme.colorScheme.onSurface
                    )
                    
                    Spacer(modifier = Modifier.height(8.dp))
                    
                    Text(
                        text = report.content.take(200) + if (report.content.length > 200) "..." else "",
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurface
                    )
                }
            }
            
            Spacer(modifier = Modifier.height(16.dp))
            
            // Action buttons
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceEvenly
            ) {
                Button(
                    onClick = { onReportShared(report) },
                    colors = ButtonDefaults.buttonColors(
                        containerColor = MaterialTheme.colorScheme.secondary
                    )
                ) {
                    Text("Share Report")
                }
                
                Button(
                    onClick = { /* TODO: Edit report */ },
                    colors = ButtonDefaults.buttonColors(
                        containerColor = MaterialTheme.colorScheme.primary
                    )
                ) {
                    Text("Edit Report")
                }
            }
        }
    }
}

@Composable
fun ReportMetricCard(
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
fun ReportHistoryCard(
    reports: List<MedicalReport>,
    onReportSelected: (MedicalReport) -> Unit,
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
                text = "📚 Report History",
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            LazyColumn(
                verticalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                items(reports.takeLast(5)) { report ->
                    ReportHistoryItemCard(
                        report = report,
                        onReportSelected = onReportSelected
                    )
                }
            }
        }
    }
}

@Composable
fun ReportHistoryItemCard(
    report: MedicalReport,
    onReportSelected: (MedicalReport) -> Unit,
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
            modifier = Modifier
                .fillMaxWidth()
                .padding(12.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Text(
                text = "📋",
                style = MaterialTheme.typography.bodyLarge
            )
            
            Spacer(modifier = Modifier.width(8.dp))
            
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = report.reportType.title,
                    style = MaterialTheme.typography.titleSmall,
                    fontWeight = FontWeight.Medium,
                    color = MaterialTheme.colorScheme.onSurface
                )
                
                Text(
                    text = "${report.specialty.title} - ${formatTimestamp(report.generatedAt)}",
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
                )
            }
            
            Button(
                onClick = { onReportSelected(report) },
                colors = ButtonDefaults.buttonColors(
                    containerColor = MaterialTheme.colorScheme.primary
                )
            ) {
                Text("View")
            }
        }
    }
}

@Composable
fun TemplateManagementCard(
    selectedSpecialty: MedicalSpecialty?,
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
                text = "📝 Template Management",
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            selectedSpecialty?.let { specialty ->
                Text(
                    text = "Specialty: ${specialty.title}",
                    style = MaterialTheme.typography.titleMedium,
                    color = MaterialTheme.colorScheme.onSurface
                )
                
                Spacer(modifier = Modifier.height(8.dp))
                
                Text(
                    text = "Available templates for ${specialty.title.lowercase()}",
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
                )
                
                Spacer(modifier = Modifier.height(12.dp))
                
                LazyColumn(
                    verticalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    items(getTemplatesForSpecialty(specialty)) { template ->
                        TemplateCard(template = template)
                    }
                }
            } ?: run {
                Text(
                    text = "Select a specialty to view available templates",
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
                )
            }
        }
    }
}

@Composable
fun TemplateCard(
    template: ReportTemplate,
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
                    text = template.name,
                    style = MaterialTheme.typography.titleSmall,
                    fontWeight = FontWeight.Medium,
                    color = MaterialTheme.colorScheme.onSurface
                )
                
                Text(
                    text = template.reportType.title,
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.primary
                )
            }
            
            Spacer(modifier = Modifier.height(4.dp))
            
            Text(
                text = template.description,
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
            )
        }
    }
}

// Helper functions
fun formatTimestamp(timestamp: kotlinx.datetime.Instant): String {
    // Format timestamp for display
    return "2 hours ago" // Simplified for demo
}

fun getTemplatesForSpecialty(specialty: MedicalSpecialty): List<ReportTemplate> {
    return when (specialty) {
        MedicalSpecialty.CARDIOLOGY -> listOf(
            ReportTemplate("Echo Report", ReportType.CONSULTATION, "Comprehensive echocardiogram report"),
            ReportTemplate("ECG Analysis", ReportType.CONSULTATION, "Electrocardiogram interpretation"),
            ReportTemplate("Cardiac Catheterization", ReportType.PROCEDURE, "Cardiac catheterization procedure report")
        )
        MedicalSpecialty.EMERGENCY -> listOf(
            ReportTemplate("Trauma Assessment", ReportType.CONSULTATION, "Trauma patient assessment"),
            ReportTemplate("Resuscitation Report", ReportType.PROCEDURE, "Cardiac arrest resuscitation"),
            ReportTemplate("Discharge Summary", ReportType.DISCHARGE, "Emergency department discharge")
        )
        MedicalSpecialty.SURGERY -> listOf(
            ReportTemplate("Pre-op Assessment", ReportType.CONSULTATION, "Pre-operative assessment"),
            ReportTemplate("Operative Report", ReportType.PROCEDURE, "Surgical procedure report"),
            ReportTemplate("Post-op Note", ReportType.PROGRESS, "Post-operative progress note")
        )
        else -> listOf(
            ReportTemplate("General Consultation", ReportType.CONSULTATION, "General medical consultation"),
            ReportTemplate("Progress Note", ReportType.PROGRESS, "Progress note template"),
            ReportTemplate("Discharge Summary", ReportType.DISCHARGE, "Discharge summary template")
        )
    }
}

// Data classes
data class MedicalReport(
    val id: String,
    val reportType: ReportType,
    val specialty: MedicalSpecialty,
    val content: String,
    val generatedAt: kotlinx.datetime.Instant,
    val completed: Boolean = false
)

data class ReportTemplate(
    val name: String,
    val reportType: ReportType,
    val description: String
)

enum class ReportType(val title: String, val description: String) {
    CONSULTATION("Consultation", "Initial patient consultation and assessment"),
    PROGRESS("Progress Note", "Daily progress notes and updates"),
    PROCEDURE("Procedure Report", "Surgical or medical procedure documentation"),
    DISCHARGE("Discharge Summary", "Patient discharge documentation"),
    REFERRAL("Referral Letter", "Specialist referral documentation")
}

enum class MedicalSpecialty(val title: String, val description: String) {
    CARDIOLOGY("Cardiology", "Heart and cardiovascular system"),
    EMERGENCY("Emergency Medicine", "Emergency and urgent care"),
    SURGERY("General Surgery", "Surgical procedures and care"),
    INTERNAL_MEDICINE("Internal Medicine", "General internal medicine"),
    PEDIATRICS("Pediatrics", "Child and adolescent care"),
    PSYCHIATRY("Psychiatry", "Mental health and behavioral care"),
    RADIOLOGY("Radiology", "Medical imaging and diagnostics"),
    ONCOLOGY("Oncology", "Cancer treatment and care")
} 