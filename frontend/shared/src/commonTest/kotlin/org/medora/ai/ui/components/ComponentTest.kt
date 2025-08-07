package org.medora.ai.ui.components

import org.medoli.ai.model.ChatMessage
import kotlinx.datetime.Clock
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertTrue

class ComponentTest {
    
    @Test
    fun testFormatTimestamp() {
        val timestamp = Clock.System.now()
        val formatted = formatTimestamp(timestamp)
        
        // Should contain hours and minutes
        assertTrue(formatted.contains(":"))
        assertTrue(formatted.length >= 4)
    }
    
    @Test
    fun testChatMessageExtensions() {
        val message = ChatMessage(
            id = "test-1",
            text = "Hello, I have a headache",
            isUser = true,
            timestamp = Clock.System.now(),
            language = "en"
        )
        
        assertEquals("Hello, I have a headache", message.getDisplayText())
        assertTrue(!message.hasMedicalContext())
        
        val medicalMessage = ChatMessage(
            id = "test-2",
            text = "Medical analysis",
            isUser = false,
            timestamp = Clock.System.now(),
            language = "en",
            medicalContext = mapOf("symptom" to "headache", "severity" to "moderate")
        )
        
        assertTrue(medicalMessage.hasMedicalContext())
    }
} 