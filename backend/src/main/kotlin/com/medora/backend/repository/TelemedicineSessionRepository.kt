package com.medora.backend.repository

import com.medora.backend.model.SessionStatus
import com.medora.backend.model.TelemedicineSession
import org.springframework.data.jpa.repository.JpaRepository
import org.springframework.data.jpa.repository.Query
import org.springframework.data.repository.query.Param
import org.springframework.stereotype.Repository

@Repository
interface TelemedicineSessionRepository : JpaRepository<TelemedicineSession, Long> {
    
    fun findBySessionId(sessionId: String): TelemedicineSession?
    
    fun findByPatientId(patientId: Long): List<TelemedicineSession>
    
    fun findByDoctorId(doctorId: Long): List<TelemedicineSession>
    
    fun findByHealthWorkerId(healthWorkerId: Long): List<TelemedicineSession>
    
    fun findBySessionStatus(sessionStatus: SessionStatus): List<TelemedicineSession>
    
    fun findByIsEmergencyTrue(): List<TelemedicineSession>
    
    @Query("SELECT ts FROM TelemedicineSession ts WHERE ts.patient.id = :patientId AND ts.sessionStatus = :status")
    fun findByPatientIdAndSessionStatus(@Param("patientId") patientId: Long, @Param("status") status: SessionStatus): List<TelemedicineSession>
    
    @Query("SELECT ts FROM TelemedicineSession ts WHERE ts.doctor.id = :doctorId AND ts.sessionStatus = :status")
    fun findByDoctorIdAndSessionStatus(@Param("doctorId") doctorId: Long, @Param("status") status: SessionStatus): List<TelemedicineSession>
    
    @Query("SELECT ts FROM TelemedicineSession ts WHERE ts.healthWorker.id = :healthWorkerId AND ts.sessionStatus = :status")
    fun findByHealthWorkerIdAndSessionStatus(@Param("healthWorkerId") healthWorkerId: Long, @Param("status") status: SessionStatus): List<TelemedicineSession>
    
    @Query("SELECT ts FROM TelemedicineSession ts WHERE ts.scheduledDate >= :startDate AND ts.scheduledDate <= :endDate")
    fun findByScheduledDateBetween(@Param("startDate") startDate: java.time.LocalDateTime, @Param("endDate") endDate: java.time.LocalDateTime): List<TelemedicineSession>
    
    @Query("SELECT ts FROM TelemedicineSession ts WHERE ts.patient.id = :patientId AND ts.isEmergency = true")
    fun findEmergencySessionsByPatientId(@Param("patientId") patientId: Long): List<TelemedicineSession>
    
    @Query("SELECT ts FROM TelemedicineSession ts WHERE ts.doctor.id = :doctorId AND ts.isEmergency = true")
    fun findEmergencySessionsByDoctorId(@Param("doctorId") doctorId: Long): List<TelemedicineSession>
    
    @Query("SELECT COUNT(ts) FROM TelemedicineSession ts WHERE ts.patient.id = :patientId AND ts.sessionStatus = 'COMPLETED'")
    fun countCompletedSessionsByPatientId(@Param("patientId") patientId: Long): Long
    
    @Query("SELECT COUNT(ts) FROM TelemedicineSession ts WHERE ts.doctor.id = :doctorId AND ts.sessionStatus = 'COMPLETED'")
    fun countCompletedSessionsByDoctorId(@Param("doctorId") doctorId: Long): Long
    
    @Query("SELECT ts FROM TelemedicineSession ts WHERE ts.sessionStatus = 'IN_PROGRESS' ORDER BY ts.startTime ASC")
    fun findActiveSessionsOrderedByStartTime(): List<TelemedicineSession>
    
    @Query("SELECT ts FROM TelemedicineSession ts WHERE ts.sessionStatus = 'SCHEDULED' AND ts.scheduledDate >= :now ORDER BY ts.scheduledDate ASC")
    fun findUpcomingSessions(@Param("now") now: java.time.LocalDateTime): List<TelemedicineSession>
} 