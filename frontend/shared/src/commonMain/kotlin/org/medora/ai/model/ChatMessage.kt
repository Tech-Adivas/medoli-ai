package org.medora.ai.model

import kotlinx.serialization.Serializable
import kotlinx.datetime.Instant

@Serializable
data class ChatMessage(
    val id: String,
    val text: String,
    val isUser: Boolean,
    val timestamp: Instant,
    val language: String = "en",
    val confidence: Double? = null,
    val intent: String? = null,
    val medicalContext: Map<String, String>? = null,
    val medicalAnalysis: MedicalAnalysis? = null
)

@Serializable
data class MedicalAnalysis(
    val id: String,
    val imageType: String,
    val analysisResult: Map<String, String>,
    val aiExplanation: String,
    val confidenceScore: Double,
    val severityLevel: String,
    val createdAt: Instant
)

@Serializable
data class SymptomAnalysis(
    val id: String,
    val symptoms: List<String>,
    val analysis: String,
    val recommendations: List<String>,
    val severity: SeverityLevel,
    val createdAt: Instant
)

@Serializable
enum class SeverityLevel {
    LOW, MEDIUM, HIGH, CRITICAL
}

@Serializable
data class User(
    val id: String,
    val username: String,
    val email: String,
    val fullName: String,
    val role: UserRole,
    val preferredLanguage: String = "en",
    val createdAt: Instant
)

@Serializable
enum class UserRole {
    PATIENT, DOCTOR, HEALTH_WORKER, ADMIN
} 