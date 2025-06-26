package com.medora.backend.repository

import com.medora.backend.model.Role
import com.medora.backend.model.User
import org.springframework.data.jpa.repository.JpaRepository
import org.springframework.data.jpa.repository.Query
import org.springframework.data.repository.query.Param
import org.springframework.stereotype.Repository

@Repository
interface UserRepository : JpaRepository<User, Long> {
    
    fun findByUsername(username: String): User?
    
    fun findByEmail(email: String): User?
    
    fun findByRole(role: Role): List<User>
    
    fun findByIsActiveTrue(): List<User>
    
    fun findByIsVerifiedTrue(): List<User>
    
    fun findByPreferredLanguage(language: String): List<User>
    
    fun findByVillage(village: String): List<User>
    
    fun findByDistrict(district: String): List<User>
    
    fun findByState(state: String): List<User>
    
    @Query("SELECT u FROM User u WHERE u.role = :role AND u.isActive = true")
    fun findActiveUsersByRole(@Param("role") role: Role): List<User>
    
    @Query("SELECT u FROM User u WHERE u.role = 'DOCTOR' AND u.specialization LIKE %:specialization%")
    fun findDoctorsBySpecialization(@Param("specialization") specialization: String): List<User>
    
    @Query("SELECT u FROM User u WHERE u.role = 'HEALTH_WORKER' AND u.assignedVillage = :village")
    fun findHealthWorkersByVillage(@Param("village") village: String): List<User>
    
    @Query("SELECT u FROM User u WHERE u.role = 'PATIENT' AND u.village = :village")
    fun findPatientsByVillage(@Param("village") village: String): List<User>
    
    @Query("SELECT u FROM User u WHERE u.role = 'DOCTOR' AND u.yearsOfExperience >= :minExperience")
    fun findDoctorsByMinExperience(@Param("minExperience") minExperience: Int): List<User>
    
    @Query("SELECT u FROM User u WHERE u.role = 'HEALTH_WORKER' AND u.trainingCompleted = true")
    fun findTrainedHealthWorkers(): List<User>
    
    @Query("SELECT u FROM User u WHERE u.role = 'PATIENT' AND u.patientId = :patientId")
    fun findByPatientId(@Param("patientId") patientId: String): User?
    
    @Query("SELECT u FROM User u WHERE u.role = 'HEALTH_WORKER' AND u.healthWorkerId = :healthWorkerId")
    fun findByHealthWorkerId(@Param("healthWorkerId") healthWorkerId: String): User?
    
    @Query("SELECT u FROM User u WHERE u.role = 'DOCTOR' AND u.medicalLicenseNumber = :licenseNumber")
    fun findByMedicalLicenseNumber(@Param("licenseNumber") licenseNumber: String): User?
    
    @Query("SELECT COUNT(u) FROM User u WHERE u.role = :role AND u.isActive = true")
    fun countActiveUsersByRole(@Param("role") role: Role): Long
    
    @Query("SELECT COUNT(u) FROM User u WHERE u.role = 'PATIENT' AND u.village = :village")
    fun countPatientsByVillage(@Param("village") village: String): Long
    
    @Query("SELECT COUNT(u) FROM User u WHERE u.role = 'HEALTH_WORKER' AND u.assignedVillage = :village")
    fun countHealthWorkersByVillage(@Param("village") village: String): Long
    
    @Query("SELECT u FROM User u WHERE u.role = 'DOCTOR' AND u.isActive = true ORDER BY u.yearsOfExperience DESC")
    fun findActiveDoctorsOrderByExperience(): List<User>
    
    @Query("SELECT u FROM User u WHERE u.role = 'HEALTH_WORKER' AND u.isActive = true AND u.trainingCompleted = true ORDER BY u.createdAt ASC")
    fun findTrainedActiveHealthWorkersOrderByRegistration(): List<User>
} 