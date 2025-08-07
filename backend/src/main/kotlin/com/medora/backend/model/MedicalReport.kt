package com.medora.backend.model

import jakarta.persistence.*
import java.time.LocalDateTime

@Entity
@Table(name = "medical_reports")
data class MedicalReport(
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    val id: Long? = null,
    
    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "patient_id", nullable = false)
    val patient: User,
    
    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "doctor_id")
    val doctor: User? = null,
    
    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "health_worker_id")
    val healthWorker: User? = null,
    
    @Enumerated(EnumType.STRING)
    @Column(name = "report_type", nullable = false)
    val reportType: ReportType,
    
    @Column(name = "report_title", nullable = false)
    val reportTitle: String,
    
    @Column(name = "report_date", nullable = false)
    val reportDate: LocalDateTime = LocalDateTime.now(),
    
    @Column(name = "test_date")
    val testDate: LocalDateTime? = null,
    
    @Column(name = "symptoms", columnDefinition = "TEXT")
    val symptoms: String? = null,
    
    @Column(name = "diagnosis", columnDefinition = "TEXT")
    val diagnosis: String? = null,
    
    @Column(name = "recommendations", columnDefinition = "TEXT")
    val recommendations: String? = null,
    
    @Enumerated(EnumType.STRING)
    @Column(name = "severity_level")
    val severityLevel: SeverityLevel = SeverityLevel.NORMAL,
    
    @Column(name = "is_critical", nullable = false)
    val isCritical: Boolean = false,
    
    @Column(name = "requires_immediate_attention", nullable = false)
    val requiresImmediateAttention: Boolean = false,
    
    @Column(name = "file_path")
    val filePath: String? = null,
    
    @Column(name = "file_size")
    val fileSize: Long? = null,
    
    @Column(name = "file_type")
    val fileType: String? = null,
    
    @Column(name = "ai_analysis_result", columnDefinition = "TEXT")
    val aiAnalysisResult: String? = null,
    
    @Column(name = "ai_confidence_score")
    val aiConfidenceScore: Double? = null,
    
    @Column(name = "is_offline_synced", nullable = false)
    val isOfflineSynced: Boolean = false,
    
    @Column(name = "created_at", nullable = false)
    val createdAt: LocalDateTime = LocalDateTime.now(),
    
    @Column(name = "updated_at")
    val updatedAt: LocalDateTime = LocalDateTime.now(),
    
    // Specific fields for different report types
    @OneToMany(mappedBy = "medicalReport", cascade = [CascadeType.ALL], fetch = FetchType.LAZY)
    val testResults: MutableList<TestResult> = mutableListOf(),
    
    @OneToMany(mappedBy = "medicalReport", cascade = [CascadeType.ALL], fetch = FetchType.LAZY)
    val prescriptions: MutableList<Prescription> = mutableListOf(),
    
    @OneToMany(mappedBy = "medicalReport", cascade = [CascadeType.ALL], fetch = FetchType.LAZY)
    val images: MutableList<MedicalImage> = mutableListOf()
)

enum class ReportType {
    X_RAY, ECG, BLOOD_TEST, URINE_TEST, ULTRASOUND, CT_SCAN, MRI, 
    GENERAL_CHECKUP, VITAL_SIGNS, NUTRITION_ASSESSMENT, 
    TELEMEDICINE_CONSULTATION, EMERGENCY_ASSESSMENT
}

enum class SeverityLevel {
    NORMAL, MILD, MODERATE, SEVERE, CRITICAL
}

@Entity
@Table(name = "test_results")
data class TestResult(
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    val id: Long? = null,
    
    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "medical_report_id", nullable = false)
    val medicalReport: MedicalReport,
    
    @Column(name = "test_name", nullable = false)
    val testName: String,
    
    @Column(name = "test_value")
    val testValue: String? = null,
    
    @Column(name = "normal_range")
    val normalRange: String? = null,
    
    @Column(name = "unit")
    val unit: String? = null,
    
    @Enumerated(EnumType.STRING)
    @Column(name = "result_status")
    val resultStatus: ResultStatus = ResultStatus.NORMAL,
    
    @Column(name = "remarks")
    val remarks: String? = null
)

enum class ResultStatus {
    NORMAL, LOW, HIGH, ABNORMAL, CRITICAL
}

@Entity
@Table(name = "medical_images")
data class MedicalImage(
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    val id: Long? = null,
    
    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "medical_report_id", nullable = false)
    val medicalReport: MedicalReport,
    
    @Column(name = "image_path", nullable = false)
    val imagePath: String,
    
    @Column(name = "image_type")
    @Enumerated(EnumType.STRING)
    val imageType: ImageType,
    
    @Column(name = "ai_analysis")
    val aiAnalysis: String? = null,
    
    @Column(name = "ai_findings")
    val aiFindings: String? = null,
    
    @Column(name = "confidence_score")
    val confidenceScore: Double? = null,
    
    @Column(name = "uploaded_at", nullable = false)
    val uploadedAt: LocalDateTime = LocalDateTime.now()
)

enum class ImageType {
    X_RAY, ECG, ULTRASOUND, CT_SCAN, MRI, GENERAL_PHOTO, DOCUMENT
} 