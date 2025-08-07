package org.medoli.ai

import kotlin.test.*

class ApplicationTest {

    @Test
    fun testGreeting() {
        val greeting = Greeting().greet()
        assertTrue(greeting.isNotEmpty())
        assertTrue(greeting.contains("Web (Kotlin/JS)"))
    }
}