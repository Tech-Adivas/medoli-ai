package com.medora.backend.repository

import com.medora.backend.model.MedicalReport
import com.medora.backend.model.ReportType
import com.medora.backend.model.SeverityLevel
import org.springframework.data.jpa.repository.JpaRepository
import org.springframework.data.jpa.repository.Query
import org.springframework.data.repository.query.Param
import org.springframework.stereotype.Repository
import java.time.LocalDateTime

@Repository
interface MedicalReportRepository : JpaRepository<MedicalReport, Long> {
    
    fun findByPatientId(patientId: Long): List<MedicalReport>
    
    fun findByDoctorId(doctorId: Long): List<MedicalReport>
    
    fun findByHealthWorkerId(healthWorkerId: Long): List<MedicalReport>
    
    fun findByIsCriticalTrue(): List<MedicalReport>
    
    fun findByReportType(reportType: ReportType): List<MedicalReport>
    
    fun findBySeverityLevel(severityLevel: SeverityLevel): List<MedicalReport>
    
    fun findByReportDateBetween(startDate: LocalDateTime, endDate: LocalDateTime): List<MedicalReport>
    
    fun findByIsOfflineSyncedFalse(): List<MedicalReport>
    
    @Query("SELECT mr FROM MedicalReport mr WHERE mr.patient.id = :patientId AND mr.reportType = :reportType")
    fun findByPatientIdAndReportType(@Param("patientId") patientId: Long, @Param("reportType") reportType: ReportType): List<MedicalReport>
    
    @Query("SELECT mr FROM MedicalReport mr WHERE mr.patient.id = :patientId AND mr.severityLevel = :severityLevel")
    fun findByPatientIdAndSeverityLevel(@Param("patientId") patientId: Long, @Param("severityLevel") severityLevel: SeverityLevel): List<MedicalReport>
    
    @Query("SELECT mr FROM MedicalReport mr WHERE mr.patient.id = :patientId AND mr.reportDate >= :startDate")
    fun findByPatientIdAndReportDateAfter(@Param("patientId") patientId: Long, @Param("startDate") startDate: LocalDateTime): List<MedicalReport>
    
    @Query("SELECT COUNT(mr) FROM MedicalReport mr WHERE mr.patient.id = :patientId AND mr.isCritical = true")
    fun countCriticalReportsByPatientId(@Param("patientId") patientId: Long): Long
    
    @Query("SELECT mr FROM MedicalReport mr WHERE mr.requiresImmediateAttention = true ORDER BY mr.reportDate DESC")
    fun findReportsRequiringImmediateAttention(): List<MedicalReport>
    
    @Query("SELECT mr FROM MedicalReport mr WHERE mr.patient.id = :patientId ORDER BY mr.reportDate DESC LIMIT :limit")
    fun findRecentReportsByPatientId(@Param("patientId") patientId: Long, @Param("limit") limit: Int): List<MedicalReport>
    
    fun findByIdIn(ids: List<Long>): List<MedicalReport>
}   