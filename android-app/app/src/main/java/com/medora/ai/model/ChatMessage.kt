package com.medora.ai.model

data class ChatMessage(
    val id: String,
    val text: String,
    val isFromUser: Boolean,
    val timestamp: Long,
    val language: String = "en",
    val confidence: Float? = null,
    val isError: Boolean = false
)

data class HealthMetric(
    val id: String,
    val name: String,
    val value: String,
    val unit: String,
    val status: String, // normal, warning, critical
    val timestamp: Long,
    val description: String? = null
)

data class MedicalAnalysis(
    val id: String,
    val type: String,
    val result: String,
    val confidence: Float,
    val severity: String,
    val recommendations: List<String>,
    val timestamp: Long,
    val imageUri: String? = null
)

data class ChatResponse(
    val response: String,
    val confidence: Float,
    val language: String
)

data class MedicalImageAnalysisResponse(
    val analysis: String,
    val confidence: Float,
    val severity: String,
    val recommendations: List<String>
)

data class EmergencyContact(
    val name: String,
    val number: String,
    val type: String
)

data class HealthTip(
    val title: String,
    val description: String,
    val category: String
)
