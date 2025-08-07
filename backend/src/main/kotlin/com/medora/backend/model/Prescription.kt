package com.medora.backend.model

import jakarta.persistence.*
import java.time.LocalDateTime

@Entity
@Table(name = "prescriptions")
data class Prescription(
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    val id: Long? = null,
    
    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "medical_report_id", nullable = false)
    val medicalReport: MedicalReport,
    
    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "doctor_id", nullable = false)
    val doctor: User,
    
    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "telemedicine_session_id")
    val telemedicineSession: TelemedicineSession? = null,
    
    @Column(name = "prescription_date", nullable = false)
    val prescriptionDate: LocalDateTime = LocalDateTime.now(),
    
    @Column(name = "diagnosis", columnDefinition = "TEXT")
    val diagnosis: String? = null,
    
    @Column(name = "treatment_plan", columnDefinition = "TEXT")
    val treatmentPlan: String? = null,
    
    @Column(name = "instructions", columnDefinition = "TEXT")
    val instructions: String? = null,
    
    @Column(name = "follow_up_date")
    val followUpDate: LocalDateTime? = null,
    
    @Column(name = "is_active", nullable = false)
    val isActive: Boolean = true,
    
    @Column(name = "created_at", nullable = false)
    val createdAt: LocalDateTime = LocalDateTime.now(),
    
    @Column(name = "updated_at")
    val updatedAt: LocalDateTime = LocalDateTime.now(),
    
    @OneToMany(mappedBy = "prescription", cascade = [CascadeType.ALL], fetch = FetchType.LAZY)
    val medications: MutableList<Medication> = mutableListOf()
)

@Entity
@Table(name = "medications")
data class Medication(
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    val id: Long? = null,
    
    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "prescription_id", nullable = false)
    val prescription: Prescription,
    
    @Column(name = "medicine_name", nullable = false)
    val medicineName: String,
    
    @Column(name = "dosage")
    val dosage: String? = null,
    
    @Column(name = "frequency")
    val frequency: String? = null,
    
    @Column(name = "duration")
    val duration: String? = null,
    
    @Column(name = "instructions")
    val instructions: String? = null,
    
    @Column(name = "quantity")
    val quantity: Int? = null,
    
    @Column(name = "is_generic_available")
    val isGenericAvailable: Boolean = false,
    
    @Column(name = "generic_name")
    val genericName: String? = null,
    
    @Column(name = "cost")
    val cost: Double? = null
) 