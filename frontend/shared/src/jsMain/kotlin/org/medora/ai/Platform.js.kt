package org.medora.ai

class WebPlatform : Platform {
    override val name: String = "Web (Kotlin/JS)"
}

actual fun getPlatform(): Platform = WebPlatform()