package com.medora.backend.service

import com.medora.backend.model.*
import com.medora.backend.repository.TelemedicineSessionRepository
import com.medora.backend.repository.SessionMessageRepository
import com.medora.backend.repository.UserRepository
import org.springframework.stereotype.Service
import java.time.LocalDateTime
import java.util.UUID

@Service
class TelemedicineService(
    private val telemedicineSessionRepository: TelemedicineSessionRepository,
    private val sessionMessageRepository: SessionMessageRepository,
    private val userRepository: UserRepository
) {

    suspend fun createSession(
        patientId: Long,
        doctorId: Long,
        scheduledDate: LocalDateTime? = null,
        isEmergency: Boolean = false
    ): TelemedicineSession {
        val patient = userRepository.findById(patientId).orElseThrow { 
            IllegalArgumentException("Patient not found") 
        }
        val doctor = userRepository.findById(doctorId).orElseThrow { 
            IllegalArgumentException("Doctor not found") 
        }
        
        val sessionId = generateSessionId()
        val sessionStatus = if (isEmergency) SessionStatus.SCHEDULED else SessionStatus.SCHEDULED
        
        val session = TelemedicineSession(
            patient = patient,
            doctor = doctor,
            sessionId = sessionId,
            scheduledDate = scheduledDate,
            isEmergency = isEmergency,
            sessionStatus = sessionStatus
        )
        
        return telemedicineSessionRepository.save(session)
    }

    suspend fun createHealthWorkerSession(
        patientId: Long,
        healthWorkerId: Long,
        doctorId: Long,
        patientSymptoms: String,
        isEmergency: Boolean = false
    ): TelemedicineSession {
        val patient = userRepository.findById(patientId).orElseThrow { 
            IllegalArgumentException("Patient not found") 
        }
        val healthWorker = userRepository.findById(healthWorkerId).orElseThrow { 
            IllegalArgumentException("Health worker not found") 
        }
        val doctor = userRepository.findById(doctorId).orElseThrow { 
            IllegalArgumentException("Doctor not found") 
        }
        
        val sessionId = generateSessionId()
        
        val session = TelemedicineSession(
            patient = patient,
            doctor = doctor,
            sessionId = sessionId,
            patientSymptoms = patientSymptoms,
            isEmergency = isEmergency,
            sessionStatus = SessionStatus.SCHEDULED
        )
        
        return telemedicineSessionRepository.save(session)
    }

    suspend fun getSessionBySessionId(sessionId: String): TelemedicineSession? {
        return telemedicineSessionRepository.findBySessionId(sessionId)
    }

    suspend fun getSessionsByPatientId(patientId: Long): List<TelemedicineSession> {
        return telemedicineSessionRepository.findByPatientId(patientId)
    }

    suspend fun getSessionsByDoctorId(doctorId: Long): List<TelemedicineSession> {
        return telemedicineSessionRepository.findByDoctorId(doctorId)
    }

    suspend fun getSessionsByHealthWorkerId(healthWorkerId: Long): List<TelemedicineSession> {
        return telemedicineSessionRepository.findByHealthWorkerId(healthWorkerId)
    }

    suspend fun startSession(sessionId: String): TelemedicineSession {
        var session = telemedicineSessionRepository.findBySessionId(sessionId)
            ?: throw IllegalArgumentException("Session not found")
        if (session.sessionStatus != SessionStatus.SCHEDULED) {
            throw IllegalStateException("Session is not scheduled")
        }
        session = session.copy(
            sessionStatus = SessionStatus.IN_PROGRESS,
            startTime = LocalDateTime.now()
        )
        return telemedicineSessionRepository.save(session)
    }

    suspend fun endSession(
        sessionId: String,
        diagnosis: String? = null,
        prescriptionGiven: Boolean = false,
        followUpRequired: Boolean = false,
        followUpDate: LocalDateTime? = null
    ): TelemedicineSession {
        var session = telemedicineSessionRepository.findBySessionId(sessionId)
            ?: throw IllegalArgumentException("Session not found")
        if (session.sessionStatus != SessionStatus.IN_PROGRESS) {
            throw IllegalStateException("Session is not in progress")
        }
        session = session.copy(
            sessionStatus = SessionStatus.COMPLETED,
            endTime = LocalDateTime.now(),
            doctorDiagnosis = diagnosis,
            prescriptionGiven = prescriptionGiven,
            followUpRequired = followUpRequired,
            followUpDate = followUpDate
        )
        // Calculate session duration
        session.startTime?.let { startTime ->
            session.endTime?.let { endTime ->
                session = session.copy(
                    sessionDurationMinutes = java.time.Duration.between(startTime, endTime).toMinutes().toInt()
                )
            }
        }
        return telemedicineSessionRepository.save(session)
    }

    suspend fun cancelSession(sessionId: String): TelemedicineSession {
        var session = telemedicineSessionRepository.findBySessionId(sessionId)
            ?: throw IllegalArgumentException("Session not found")
        if (session.sessionStatus == SessionStatus.COMPLETED) {
            throw IllegalStateException("Cannot cancel completed session")
        }
        session = session.copy(sessionStatus = SessionStatus.CANCELLED)
        return telemedicineSessionRepository.save(session)
    }

    suspend fun getAvailableDoctors(
        specialization: String? = null,
        language: String? = null
    ): List<DoctorInfo> {
        val doctors = userRepository.findByRole(Role.DOCTOR)
        
        return doctors.filter { doctor ->
            doctor.isActive && 
            (specialization == null || doctor.specialization?.contains(specialization, ignoreCase = true) == true) &&
            (language == null || doctor.preferredLanguage == language)
        }.map { doctor ->
            DoctorInfo(
                id = doctor.id!!,
                name = doctor.fullName,
                specialization = doctor.specialization ?: "",
                qualification = doctor.qualification ?: "",
                yearsOfExperience = doctor.yearsOfExperience ?: 0,
                languages = listOf(doctor.preferredLanguage),
                isAvailable = true, // This should be checked from availability service
                rating = 4.5, // This should come from rating service
                consultationFee = 500.0 // This should come from pricing service
            )
        }
    }

    suspend fun getEmergencyDoctors(): List<DoctorInfo> {
        val doctors = userRepository.findByRole(Role.DOCTOR)
        
        return doctors.filter { doctor ->
            doctor.isActive && doctor.specialization?.contains("emergency", ignoreCase = true) == true
        }.map { doctor ->
            DoctorInfo(
                id = doctor.id!!,
                name = doctor.fullName,
                specialization = doctor.specialization ?: "",
                qualification = doctor.qualification ?: "",
                yearsOfExperience = doctor.yearsOfExperience ?: 0,
                languages = listOf(doctor.preferredLanguage),
                isAvailable = true,
                rating = 4.5,
                consultationFee = 1000.0 // Higher fee for emergency
            )
        }
    }

    suspend fun sendMessage(
        sessionId: String,
        senderId: Long,
        message: String,
        messageType: MessageType = MessageType.TEXT
    ): SessionMessage {
        val session = telemedicineSessionRepository.findBySessionId(sessionId)
            ?: throw IllegalArgumentException("Session not found")
        
        val sender = userRepository.findById(senderId).orElseThrow { 
            IllegalArgumentException("Sender not found") 
        }
        
        val sessionMessage = SessionMessage(
            telemedicineSession = session,
            sender = sender,
            message = message,
            messageType = messageType
        )
        
        return sessionMessageRepository.save(sessionMessage)
    }

    suspend fun getSessionMessages(sessionId: String): List<SessionMessage> {
        val session = telemedicineSessionRepository.findBySessionId(sessionId)
            ?: throw IllegalArgumentException("Session not found")
        
        return sessionMessageRepository.findByTelemedicineSessionOrderByTimestampAsc(session)
    }

    suspend fun markMessageAsRead(messageId: Long): SessionMessage {
        val message = sessionMessageRepository.findById(messageId).orElseThrow { 
            IllegalArgumentException("Message not found") 
        }
        
        val updatedMessage = message.copy(isRead = true)
        return sessionMessageRepository.save(updatedMessage)
    }

    suspend fun getSessionStatistics(sessionId: String): SessionStatistics {
        val session = telemedicineSessionRepository.findBySessionId(sessionId)
            ?: throw IllegalArgumentException("Session not found")
        
        val messages = sessionMessageRepository.findByTelemedicineSession(session)
        val duration = session.sessionDurationMinutes ?: 0
        val messageCount = messages.size
        val participants = listOfNotNull(
            session.patient.id,
            session.doctor.id,
            session.healthWorker?.id
        ).size
        
        return SessionStatistics(
            sessionId = sessionId,
            duration = duration.toLong(),
            messageCount = messageCount,
            participants = participants,
            connectionQuality = session.connectionQuality ?: "GOOD",
            startTime = session.startTime ?: LocalDateTime.now(),
            endTime = session.endTime
        )
    }

    suspend fun getConnectionQuality(sessionId: String): ConnectionQuality {
        val session = telemedicineSessionRepository.findBySessionId(sessionId)
            ?: throw IllegalArgumentException("Session not found")
        
        return ConnectionQuality(
            sessionId = sessionId,
            quality = session.connectionQuality ?: "GOOD",
            bandwidth = 2.0, // This should come from actual connection monitoring
            latency = 50.0, // This should come from actual connection monitoring
            packetLoss = 0.1 // This should come from actual connection monitoring
        )
    }

    suspend fun handleUserJoinSession(sessionId: String, userId: Long) {
        // Handle user joining session for real-time communication
        // This would typically involve WebSocket management
    }

    suspend fun handleUserLeaveSession(sessionId: String, userId: Long) {
        // Handle user leaving session for real-time communication
        // This would typically involve WebSocket management
    }

    suspend fun getActiveSessions(): List<TelemedicineSession> {
        return telemedicineSessionRepository.findBySessionStatus(SessionStatus.IN_PROGRESS)
    }

    suspend fun getScheduledSessions(): List<TelemedicineSession> {
        return telemedicineSessionRepository.findBySessionStatus(SessionStatus.SCHEDULED)
    }

    suspend fun getCompletedSessions(): List<TelemedicineSession> {
        return telemedicineSessionRepository.findBySessionStatus(SessionStatus.COMPLETED)
    }

    suspend fun getEmergencySessions(): List<TelemedicineSession> {
        return telemedicineSessionRepository.findByIsEmergencyTrue()
    }

    private fun generateSessionId(): String {
        return "TM-${UUID.randomUUID().toString().substring(0, 8).uppercase()}"
    }
} 