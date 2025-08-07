package com.medora.backend.controller

import com.medora.backend.model.*
import com.medora.backend.service.TelemedicineService
import org.springframework.http.ResponseEntity
import org.springframework.messaging.handler.annotation.MessageMapping
import org.springframework.messaging.handler.annotation.SendTo
import org.springframework.messaging.simp.SimpMessagingTemplate
import org.springframework.web.bind.annotation.*
import java.time.LocalDateTime

@RestController
@RequestMapping("/api/telemedicine")
@CrossOrigin(origins = ["*"])
class TelemedicineController(
    private val telemedicineService: TelemedicineService,
    private val messagingTemplate: SimpMessagingTemplate
) {

    /**
     * Create a new telemedicine session
     */
    @PostMapping("/sessions")
    suspend fun createSession(
        @RequestBody request: CreateSessionRequest
    ): ResponseEntity<TelemedicineSession> {
        try {
            val session = telemedicineService.createSession(
                patientId = request.patientId,
                doctorId = request.doctorId,
                scheduledDate = request.scheduledDate,
                isEmergency = request.isEmergency
            )
            return ResponseEntity.ok(session)
        } catch (e: Exception) {
            return ResponseEntity.badRequest().build()
        }
    }

    /**
     * Get session by ID
     */
    @GetMapping("/sessions/{sessionId}")
    suspend fun getSession(@PathVariable sessionId: String): ResponseEntity<TelemedicineSession> {
        val session = telemedicineService.getSessionBySessionId(sessionId)
        return if (session != null) ResponseEntity.ok(session) else ResponseEntity.notFound().build()
    }

    /**
     * Get sessions by patient ID
     */
    @GetMapping("/sessions/patient/{patientId}")
    suspend fun getSessionsByPatient(@PathVariable patientId: Long): ResponseEntity<List<TelemedicineSession>> {
        val sessions = telemedicineService.getSessionsByPatientId(patientId)
        return ResponseEntity.ok(sessions)
    }

    /**
     * Get sessions by doctor ID
     */
    @GetMapping("/sessions/doctor/{doctorId}")
    suspend fun getSessionsByDoctor(@PathVariable doctorId: Long): ResponseEntity<List<TelemedicineSession>> {
        val sessions = telemedicineService.getSessionsByDoctorId(doctorId)
        return ResponseEntity.ok(sessions)
    }

    /**
     * Start a telemedicine session
     */
    @PostMapping("/sessions/{sessionId}/start")
    suspend fun startSession(@PathVariable sessionId: String): ResponseEntity<TelemedicineSession> {
        try {
            val session = telemedicineService.startSession(sessionId)
            return ResponseEntity.ok(session)
        } catch (e: Exception) {
            return ResponseEntity.badRequest().build()
        }
    }

    /**
     * End a telemedicine session
     */
    @PostMapping("/sessions/{sessionId}/end")
    suspend fun endSession(
        @PathVariable sessionId: String,
        @RequestBody request: EndSessionRequest
    ): ResponseEntity<TelemedicineSession> {
        try {
            val session = telemedicineService.endSession(
                sessionId = sessionId,
                diagnosis = request.diagnosis,
                prescriptionGiven = request.prescriptionGiven,
                followUpRequired = request.followUpRequired,
                followUpDate = request.followUpDate
            )
            return ResponseEntity.ok(session)
        } catch (e: Exception) {
            return ResponseEntity.badRequest().build()
        }
    }

    /**
     * Cancel a telemedicine session
     */
    @PostMapping("/sessions/{sessionId}/cancel")
    suspend fun cancelSession(@PathVariable sessionId: String): ResponseEntity<TelemedicineSession> {
        try {
            val session = telemedicineService.cancelSession(sessionId)
            return ResponseEntity.ok(session)
        } catch (e: Exception) {
            return ResponseEntity.badRequest().build()
        }
    }

    /**
     * Get available doctors for telemedicine
     */
    @GetMapping("/doctors/available")
    suspend fun getAvailableDoctors(
        @RequestParam("specialization") specialization: String? = null,
        @RequestParam("language") language: String? = null
    ): ResponseEntity<List<DoctorInfo>> {
        val doctors = telemedicineService.getAvailableDoctors(specialization, language)
        return ResponseEntity.ok(doctors)
    }

    /**
     * Get emergency doctors
     */
    @GetMapping("/doctors/emergency")
    suspend fun getEmergencyDoctors(): ResponseEntity<List<DoctorInfo>> {
        val doctors = telemedicineService.getEmergencyDoctors()
        return ResponseEntity.ok(doctors)
    }

    /**
     * Send message in session
     */
    @PostMapping("/sessions/{sessionId}/messages")
    suspend fun sendMessage(
        @PathVariable sessionId: String,
        @RequestBody request: SendMessageRequest
    ): ResponseEntity<SessionMessage> {
        try {
            val message = telemedicineService.sendMessage(
                sessionId = sessionId,
                senderId = request.senderId,
                message = request.message,
                messageType = request.messageType
            )
            return ResponseEntity.ok(message)
        } catch (e: Exception) {
            return ResponseEntity.badRequest().build()
        }
    }

    /**
     * Get session messages
     */
    @GetMapping("/sessions/{sessionId}/messages")
    suspend fun getSessionMessages(@PathVariable sessionId: String): ResponseEntity<List<SessionMessage>> {
        val messages = telemedicineService.getSessionMessages(sessionId)
        return ResponseEntity.ok(messages)
    }

    /**
     * Mark message as read
     */
    @PutMapping("/messages/{messageId}/read")
    suspend fun markMessageAsRead(@PathVariable messageId: Long): ResponseEntity<SessionMessage> {
        try {
            val message = telemedicineService.markMessageAsRead(messageId)
            return ResponseEntity.ok(message)
        } catch (e: Exception) {
            return ResponseEntity.badRequest().build()
        }
    }

    /**
     * Get session statistics
     */
    @GetMapping("/sessions/{sessionId}/statistics")
    suspend fun getSessionStatistics(@PathVariable sessionId: String): ResponseEntity<SessionStatistics> {
        val statistics = telemedicineService.getSessionStatistics(sessionId)
        return ResponseEntity.ok(statistics)
    }

    /**
     * Get connection quality for session
     */
    @GetMapping("/sessions/{sessionId}/connection-quality")
    suspend fun getConnectionQuality(@PathVariable sessionId: String): ResponseEntity<ConnectionQuality> {
        val quality = telemedicineService.getConnectionQuality(sessionId)
        return ResponseEntity.ok(quality)
    }

    /**
     * WebSocket message handling for real-time communication
     */
    @MessageMapping("/telemedicine/message")
    @SendTo("/topic/telemedicine/{sessionId}")
    suspend fun handleWebSocketMessage(message: WebSocketMessage): WebSocketMessage {
        // Handle real-time messages
        return message
    }

    /**
     * Send private message to specific user
     */
    @MessageMapping("/telemedicine/private-message")
    suspend fun sendPrivateMessage(message: PrivateMessage) {
        messagingTemplate.convertAndSendToUser(
            message.recipientId.toString(),
            "/topic/private-message",
            message
        )
    }

    /**
     * Handle session join
     */
    @MessageMapping("/telemedicine/join-session")
    suspend fun handleSessionJoin(joinRequest: SessionJoinRequest) {
        telemedicineService.handleUserJoinSession(joinRequest.sessionId, joinRequest.userId)
        
        // Notify other participants
        messagingTemplate.convertAndSend(
            "/topic/telemedicine/${joinRequest.sessionId}/participants",
            "User ${joinRequest.userId} joined the session"
        )
    }

    /**
     * Handle session leave
     */
    @MessageMapping("/telemedicine/leave-session")
    suspend fun handleSessionLeave(leaveRequest: SessionLeaveRequest) {
        telemedicineService.handleUserLeaveSession(leaveRequest.sessionId, leaveRequest.userId)
        
        // Notify other participants
        messagingTemplate.convertAndSend(
            "/topic/telemedicine/${leaveRequest.sessionId}/participants",
            "User ${leaveRequest.userId} left the session"
        )
    }

    /**
     * Get rural health worker sessions
     */
    @GetMapping("/health-worker/{healthWorkerId}/sessions")
    suspend fun getHealthWorkerSessions(@PathVariable healthWorkerId: Long): ResponseEntity<List<TelemedicineSession>> {
        val sessions = telemedicineService.getSessionsByHealthWorkerId(healthWorkerId)
        return ResponseEntity.ok(sessions)
    }

    /**
     * Create session with health worker assistance
     */
    @PostMapping("/health-worker-sessions")
    suspend fun createHealthWorkerSession(
        @RequestBody request: CreateHealthWorkerSessionRequest
    ): ResponseEntity<TelemedicineSession> {
        try {
            val session = telemedicineService.createHealthWorkerSession(
                patientId = request.patientId,
                healthWorkerId = request.healthWorkerId,
                doctorId = request.doctorId,
                patientSymptoms = request.patientSymptoms,
                isEmergency = request.isEmergency
            )
            return ResponseEntity.ok(session)
        } catch (e: Exception) {
            return ResponseEntity.badRequest().build()
        }
    }
}

// Request and Response data classes
data class CreateSessionRequest(
    val patientId: Long,
    val doctorId: Long,
    val scheduledDate: LocalDateTime? = null,
    val isEmergency: Boolean = false
)

data class EndSessionRequest(
    val diagnosis: String? = null,
    val prescriptionGiven: Boolean = false,
    val followUpRequired: Boolean = false,
    val followUpDate: LocalDateTime? = null
)

data class SendMessageRequest(
    val senderId: Long,
    val message: String,
    val messageType: MessageType = MessageType.TEXT
)

data class WebSocketMessage(
    val sessionId: String,
    val senderId: Long,
    val message: String,
    val messageType: MessageType,
    val timestamp: java.time.LocalDateTime = java.time.LocalDateTime.now()
)

data class PrivateMessage(
    val sessionId: String,
    val senderId: Long,
    val recipientId: Long,
    val message: String,
    val messageType: MessageType,
    val timestamp: java.time.LocalDateTime = java.time.LocalDateTime.now()
)

data class SessionJoinRequest(
    val sessionId: String,
    val userId: Long
)

data class SessionLeaveRequest(
    val sessionId: String,
    val userId: Long
)

data class CreateHealthWorkerSessionRequest(
    val patientId: Long,
    val healthWorkerId: Long,
    val doctorId: Long,
    val patientSymptoms: String,
    val isEmergency: Boolean = false
) 