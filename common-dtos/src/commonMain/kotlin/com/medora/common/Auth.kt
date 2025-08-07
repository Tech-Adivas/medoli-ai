package com.medora.common

import kotlinx.serialization.Serializable

@Serializable
data class LoginRequest(
    val email: String,
    val password: String
)

@Serializable
data class AuthResponse(
    val token: String?,
    val email: String?,
    val roles: List<String>?,
    val error: String? = null
)