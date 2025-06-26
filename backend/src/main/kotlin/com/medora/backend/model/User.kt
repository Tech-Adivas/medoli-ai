package com.medora.backend.model

import jakarta.persistence.*
import java.time.LocalDateTime
import com.medora.backend.model.Role

@Entity
@Table(name = "users")
data class User(
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    val id: Long? = null,
    
    @Column(unique = true, nullable = false)
    val username: String,
    
    @Column(nullable = false)
    val password: String,
    
    @Column(nullable = false)
    val email: String,
    
    @Column(name = "phone_number")
    val phoneNumber: String? = null,
    
    @Column(name = "full_name", nullable = false)
    val fullName: String,
    
    @Enumerated(EnumType.STRING)
    @Column(nullable = false)
    val role: Role,
    
    @Column(name = "date_of_birth")
    val dateOfBirth: LocalDateTime? = null,
    
    @Column(name = "gender")
    @Enumerated(EnumType.STRING)
    val gender: Gender? = null,
    
    @Column(name = "blood_group")
    val bloodGroup: String? = null,
    
    @Column(name = "emergency_contact")
    val emergencyContact: String? = null,
    
    @Column(name = "address")
    val address: String? = null,
    
    @Column(name = "village")
    val village: String? = null,
    
    @Column(name = "district")
    val district: String? = null,
    
    @Column(name = "state")
    val state: String? = null,
    
    @Column(name = "pincode")
    val pincode: String? = null,
    
    @Column(name = "is_active", nullable = false)
    val isActive: Boolean = true,
    
    @Column(name = "is_verified", nullable = false)
    val isVerified: Boolean = false,
    
    @Column(name = "preferred_language")
    val preferredLanguage: String = "en", // Default to English
    
    @Column(name = "created_at", nullable = false)
    val createdAt: LocalDateTime = LocalDateTime.now(),
    
    @Column(name = "updated_at")
    val updatedAt: LocalDateTime = LocalDateTime.now(),
    
    // Doctor specific fields
    @Column(name = "medical_license_number")
    val medicalLicenseNumber: String? = null,
    
    @Column(name = "specialization")
    val specialization: String? = null,
    
    @Column(name = "years_of_experience")
    val yearsOfExperience: Int? = null,
    
    @Column(name = "qualification")
    val qualification: String? = null,
    
    // Health worker specific fields
    @Column(name = "health_worker_id")
    val healthWorkerId: String? = null,
    
    @Column(name = "assigned_village")
    val assignedVillage: String? = null,
    
    @Column(name = "training_completed")
    val trainingCompleted: Boolean = false,
    
    // Patient specific fields
    @Column(name = "patient_id")
    val patientId: String? = null,
    
    @Column(name = "family_history")
    val familyHistory: String? = null,
    
    @Column(name = "allergies")
    val allergies: String? = null,
    
    @Column(name = "current_medications")
    val currentMedications: String? = null
)

enum class Gender {
    MALE, FEMALE, OTHER
} 