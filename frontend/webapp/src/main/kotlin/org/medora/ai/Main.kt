package org.medora.ai

import org.medora.ai.Greeting
import kotlinx.browser.document

fun main() {
    document.body?.innerHTML = """
        <h1>Welcome to Medora AI</h1>
        <p>${Greeting().greet()}</p>
        <p>This is a Kotlin/JS web application.</p>
    """.trimIndent()
}