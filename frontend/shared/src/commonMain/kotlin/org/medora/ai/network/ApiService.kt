package org.medora.ai.network

import io.ktor.client.*
import io.ktor.client.call.*
import io.ktor.client.plugins.contentnegotiation.*
import io.ktor.client.request.*
import io.ktor.http.*
import io.ktor.serialization.kotlinx.json.*
import kotlinx.serialization.json.Json
import org.medora.ai.model.*

class ApiService {
    private val client = HttpClient {
        install(ContentNegotiation) {
            json(Json {
                prettyPrint = true
                isLenient = true
                ignoreUnknownKeys = true
            })
        }
    }
    
    private val baseUrl = "http://localhost:8000" // Will be configurable
    
    suspend fun sendMessage(message: String, language: String): ChatMessage {
        return client.post("$baseUrl/chat") {
            contentType(ContentType.Application.Json)
            setBody(mapOf(
                "message" to message,
                "language" to language
            ))
        }.body()
    }
    
    suspend fun analyzeMedicalImage(imageData: String, imageType: String): MedicalAnalysis {
        return client.post("$baseUrl/analyze-medical-image") {
            contentType(ContentType.Application.Json)
            setBody(mapOf(
                "image_data" to imageData,
                "image_type" to imageType
            ))
        }.body()
    }
    
    suspend fun analyzeSymptoms(symptoms: List<String>, language: String): SymptomAnalysis {
        return client.post("$baseUrl/analyze-symptoms") {
            contentType(ContentType.Application.Json)
            setBody(mapOf(
                "symptoms" to symptoms,
                "language" to language
            ))
        }.body()
    }
    
    suspend fun login(email: String, password: String): AuthResponse {
        return client.post("$baseUrl/auth/login") {
            contentType(ContentType.Application.Json)
            setBody(mapOf(
                "email" to email,
                "password" to password
            ))
        }.body()
    }
    
    suspend fun register(userData: RegisterRequest): AuthResponse {
        return client.post("$baseUrl/auth/register") {
            contentType(ContentType.Application.Json)
            setBody(userData)
        }.body()
    }
    
    suspend fun getUserProfile(): User {
        return client.get("$baseUrl/user/profile") {
            // Add authentication header
        }.body()
    }
}

@kotlinx.serialization.Serializable
data class AuthResponse(
    val token: String,
    val user: User
)

@kotlinx.serialization.Serializable
data class RegisterRequest(
    val username: String,
    val email: String,
    val password: String,
    val fullName: String,
    val preferredLanguage: String = "en"
) 