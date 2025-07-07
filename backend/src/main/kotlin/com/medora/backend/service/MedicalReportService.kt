package com.medora.backend.service

import com.medora.backend.model.MedicalReport
import com.medora.backend.model.ReportType
import com.medora.backend.model.SeverityLevel
import com.medora.backend.repository.MedicalReportRepository
import org.springframework.stereotype.Service
import java.time.LocalDateTime

@Service
class MedicalReportService(
    private val medicalReportRepository: MedicalReportRepository
) {

    suspend fun createMedicalReport(medicalReport: MedicalReport): MedicalReport {
        return medicalReportRepository.save(medicalReport)
    }

    suspend fun getMedicalReportById(id: Long): MedicalReport? {
        return medicalReportRepository.findById(id).orElse(null)
    }

    suspend fun getMedicalReportsByPatientId(patientId: Long): List<MedicalReport> {
        return medicalReportRepository.findByPatientId(patientId)
    }

    suspend fun getMedicalReportsByDoctorId(doctorId: Long): List<MedicalReport> {
        return medicalReportRepository.findByDoctorId(doctorId)
    }

    suspend fun getMedicalReportsByHealthWorkerId(healthWorkerId: Long): List<MedicalReport> {
        return medicalReportRepository.findByHealthWorkerId(healthWorkerId)
    }

    suspend fun getCriticalReports(): List<MedicalReport> {
        return medicalReportRepository.findByIsCriticalTrue()
    }

    suspend fun getReportsByType(reportType: ReportType): List<MedicalReport> {
        return medicalReportRepository.findByReportType(reportType)
    }

    suspend fun getReportsBySeverityLevel(severityLevel: SeverityLevel): List<MedicalReport> {
        return medicalReportRepository.findBySeverityLevel(severityLevel)
    }

    suspend fun updateMedicalReport(medicalReport: MedicalReport): MedicalReport {
        return medicalReportRepository.save(medicalReport)
    }

    suspend fun deleteMedicalReport(id: Long) {
        medicalReportRepository.deleteById(id)
    }

    suspend fun getReportsByDateRange(startDate: LocalDateTime, endDate: LocalDateTime): List<MedicalReport> {
        return medicalReportRepository.findByReportDateBetween(startDate, endDate)
    }

    suspend fun getOfflineReports(): List<MedicalReport> {
        return medicalReportRepository.findByIsOfflineSyncedFalse()
    }

    suspend fun markAsOfflineSynced(reportId: Long) {
        var report = medicalReportRepository.findById(reportId).orElse(null)
        report?.let {
            val updated = it.copy(isOfflineSynced = true)
            medicalReportRepository.save(updated)
        }
    }

    suspend fun getMedicalReportsByIds(ids: List<Long>): List<MedicalReport> {
        return medicalReportRepository.findByIdIn(ids)
    }
}   