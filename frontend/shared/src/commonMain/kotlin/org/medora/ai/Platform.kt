package org.medora.ai

interface Platform {
    val name: String
}

expect fun getPlatform(): Platform