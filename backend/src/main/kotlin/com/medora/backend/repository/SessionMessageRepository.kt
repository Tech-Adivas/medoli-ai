package com.medora.backend.repository

import com.medora.backend.model.SessionMessage
import com.medora.backend.model.TelemedicineSession
import org.springframework.data.jpa.repository.JpaRepository
import org.springframework.data.jpa.repository.Query
import org.springframework.data.repository.query.Param
import org.springframework.stereotype.Repository

@Repository
interface SessionMessageRepository : JpaRepository<SessionMessage, Long> {
    
    fun findByTelemedicineSession(telemedicineSession: TelemedicineSession): List<SessionMessage>
    
    fun findByTelemedicineSessionOrderByTimestampAsc(telemedicineSession: TelemedicineSession): List<SessionMessage>
    
    fun findByTelemedicineSessionOrderByTimestampDesc(telemedicineSession: TelemedicineSession): List<SessionMessage>
    
    fun findBySenderId(senderId: Long): List<SessionMessage>
    
    fun findByIsReadFalse(): List<SessionMessage>
    
    @Query("SELECT sm FROM SessionMessage sm WHERE sm.telemedicineSession.id = :sessionId ORDER BY sm.timestamp ASC")
    fun findBySessionIdOrderByTimestampAsc(@Param("sessionId") sessionId: Long): List<SessionMessage>
    
    @Query("SELECT sm FROM SessionMessage sm WHERE sm.telemedicineSession.id = :sessionId AND sm.sender.id = :senderId ORDER BY sm.timestamp ASC")
    fun findBySessionIdAndSenderIdOrderByTimestampAsc(@Param("sessionId") sessionId: Long, @Param("senderId") senderId: Long): List<SessionMessage>
    
    @Query("SELECT COUNT(sm) FROM SessionMessage sm WHERE sm.telemedicineSession.id = :sessionId AND sm.isRead = false")
    fun countUnreadMessagesBySessionId(@Param("sessionId") sessionId: Long): Long
    
    @Query("SELECT COUNT(sm) FROM SessionMessage sm WHERE sm.telemedicineSession.id = :sessionId AND sm.sender.id = :senderId AND sm.isRead = false")
    fun countUnreadMessagesBySessionIdAndSenderId(@Param("sessionId") sessionId: Long, @Param("senderId") senderId: Long): Long
    
    @Query("SELECT sm FROM SessionMessage sm WHERE sm.telemedicineSession.id = :sessionId AND sm.timestamp >= :startTime ORDER BY sm.timestamp ASC")
    fun findBySessionIdAndTimestampAfter(@Param("sessionId") sessionId: Long, @Param("startTime") startTime: java.time.LocalDateTime): List<SessionMessage>
    
    @Query("SELECT sm FROM SessionMessage sm WHERE sm.telemedicineSession.id = :sessionId AND sm.messageType = :messageType ORDER BY sm.timestamp ASC")
    fun findBySessionIdAndMessageType(@Param("sessionId") sessionId: Long, @Param("messageType") messageType: com.medora.backend.model.MessageType): List<SessionMessage>
} 