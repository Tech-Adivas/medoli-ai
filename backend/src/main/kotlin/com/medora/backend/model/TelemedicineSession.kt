package com.medora.backend.model

import jakarta.persistence.*
import java.time.LocalDateTime

@Entity
@Table(name = "telemedicine_sessions")
data class TelemedicineSession(
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    val id: Long? = null,
    
    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "patient_id", nullable = false)
    val patient: User,
    
    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "doctor_id", nullable = false)
    val doctor: User,
    
    @Column(name = "session_id", unique = true, nullable = false)
    val sessionId: String,
    
    @Column(name = "scheduled_date")
    val scheduledDate: LocalDateTime? = null,
    
    @Column(name = "start_time")
    val startTime: LocalDateTime? = null,
    
    @Column(name = "end_time")
    val endTime: LocalDateTime? = null,
    
    @Enumerated(EnumType.STRING)
    @Column(name = "session_status", nullable = false)
    val sessionStatus: SessionStatus = SessionStatus.SCHEDULED,
    
    @Column(name = "session_notes", columnDefinition = "TEXT")
    val sessionNotes: String? = null,
    
    @Column(name = "patient_symptoms", columnDefinition = "TEXT")
    val patientSymptoms: String? = null,
    
    @Column(name = "doctor_diagnosis", columnDefinition = "TEXT")
    val doctorDiagnosis: String? = null,
    
    @Column(name = "prescription_given", nullable = false)
    val prescriptionGiven: Boolean = false,
    
    @Column(name = "follow_up_required", nullable = false)
    val followUpRequired: Boolean = false,
    
    @Column(name = "follow_up_date")
    val followUpDate: LocalDateTime? = null,
    
    @Column(name = "connection_quality")
    val connectionQuality: String? = null,
    
    @Column(name = "session_duration_minutes")
    val sessionDurationMinutes: Int? = null,
    
    @Column(name = "is_emergency", nullable = false)
    val isEmergency: Boolean = false,
    
    @Column(name = "created_at", nullable = false)
    val createdAt: LocalDateTime = LocalDateTime.now(),
    
    @Column(name = "updated_at")
    val updatedAt: LocalDateTime = LocalDateTime.now(),
    
    @OneToMany(mappedBy = "telemedicineSession", cascade = [CascadeType.ALL], fetch = FetchType.LAZY)
    val prescriptions: MutableList<Prescription> = mutableListOf(),
    
    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "health_worker_id")
    val healthWorker: User? = null
)

enum class SessionStatus {
    SCHEDULED, IN_PROGRESS, COMPLETED, CANCELLED, NO_SHOW
}

@Entity
@Table(name = "session_messages")
data class SessionMessage(
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    val id: Long? = null,
    
    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "session_id", nullable = false)
    val telemedicineSession: TelemedicineSession,
    
    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "sender_id", nullable = false)
    val sender: User,
    
    @Column(name = "message", columnDefinition = "TEXT", nullable = false)
    val message: String,
    
    @Enumerated(EnumType.STRING)
    @Column(name = "message_type", nullable = false)
    val messageType: MessageType = MessageType.TEXT,
    
    @Column(name = "timestamp", nullable = false)
    val timestamp: LocalDateTime = LocalDateTime.now(),
    
    @Column(name = "is_read", nullable = false)
    val isRead: Boolean = false
)

enum class MessageType {
    TEXT, IMAGE, FILE, VOICE, SYSTEM
}

// Shared DTOs for telemedicine

data class DoctorInfo(
    val id: Long,
    val name: String,
    val specialization: String,
    val qualification: String,
    val yearsOfExperience: Int,
    val languages: List<String>,
    val isAvailable: Boolean,
    val rating: Double,
    val consultationFee: Double
)

data class SessionStatistics(
    val sessionId: String,
    val duration: Long,
    val messageCount: Int,
    val participants: Int,
    val connectionQuality: String,
    val startTime: LocalDateTime,
    val endTime: LocalDateTime?
)

data class ConnectionQuality(
    val sessionId: String,
    val quality: String,
    val bandwidth: Double,
    val latency: Double,
    val packetLoss: Double
)

data class SymptomDetectionResult(
    val symptoms: List<String>,
    val severityLevel: SeverityLevel,
    val recommendations: List<String>
) 