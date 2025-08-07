package org.medora.ai.network

import io.ktor.client.*
import io.ktor.client.call.*
import io.ktor.client.plugins.contentnegotiation.*
import io.ktor.client.plugins.logging.*
import io.ktor.client.request.*
import io.ktor.http.*
import io.ktor.serialization.kotlinx.json.*
import kotlinx.serialization.json.Json
import org.medora.ai.model.*
import kotlinx.coroutines.delay
import kotlin.math.pow

class RetryApiService {
    private val client = HttpClient {
        install(ContentNegotiation) {
            json(Json {
                prettyPrint = true
                isLenient = true
                ignoreUnknownKeys = true
            })
        }
        install(Logging) {
            level = LogLevel.INFO
        }
    }
    
    private val baseUrl = "http://localhost:8000"
    
    // Retry configuration
    private val maxRetries = 3
    private val initialDelayMs = 1000L
    private val maxDelayMs = 10000L
    private val factor = 2.0
    
    suspend fun <T> executeWithRetry(
        operation: suspend () -> T,
        maxRetries: Int = this.maxRetries,
        initialDelay: Long = initialDelayMs,
        factor: Double = this.factor,
        maxDelay: Long = maxDelayMs
    ): Result<T> {
        var currentDelay = initialDelay
        repeat(maxRetries) { attempt ->
            try {
                return Result.success(operation())
            } catch (e: Exception) {
                if (attempt == maxRetries - 1) {
                    return Result.failure(e)
                }
                
                // Check if error is retryable
                if (!isRetryableError(e)) {
                    return Result.failure(e)
                }
                
                delay(currentDelay)
                currentDelay = (currentDelay * factor).toLong().coerceAtMost(maxDelay)
            }
        }
        return Result.failure(Exception("Max retries exceeded"))
    }
    
    private fun isRetryableError(exception: Exception): Boolean {
        return when (exception) {
            is io.ktor.client.plugins.HttpRequestTimeoutException -> true
            is io.ktor.client.plugins.HttpServerErrorException -> true
            is io.ktor.client.plugins.HttpClientErrorException -> {
                // Don't retry 4xx errors except 429 (Too Many Requests)
                exception.response.status.value == 429
            }
            else -> exception.message?.contains("timeout", ignoreCase = true) == true ||
                    exception.message?.contains("connection", ignoreCase = true) == true
        }
    }
    
    suspend fun sendMessage(message: String, language: String): Result<ChatMessage> {
        return executeWithRetry {
            client.post("$baseUrl/chat") {
                contentType(ContentType.Application.Json)
                setBody(mapOf(
                    "message" to message,
                    "language" to language
                ))
            }.body()
        }
    }
    
    suspend fun analyzeMedicalImage(imageData: String, imageType: String): Result<MedicalAnalysis> {
        return executeWithRetry {
            client.post("$baseUrl/analyze-medical-image") {
                contentType(ContentType.Application.Json)
                setBody(mapOf(
                    "image_data" to imageData,
                    "image_type" to imageType
                ))
            }.body()
        }
    }
    
    suspend fun analyzeSymptoms(symptoms: List<String>, language: String): Result<SymptomAnalysis> {
        return executeWithRetry {
            client.post("$baseUrl/analyze-symptoms") {
                contentType(ContentType.Application.Json)
                setBody(mapOf(
                    "symptoms" to symptoms,
                    "language" to language
                ))
            }.body()
        }
    }
    
    suspend fun login(email: String, password: String): Result<AuthResponse> {
        return executeWithRetry {
            client.post("$baseUrl/auth/login") {
                contentType(ContentType.Application.Json)
                setBody(mapOf(
                    "email" to email,
                    "password" to password
                ))
            }.body()
        }
    }
    
    suspend fun register(userData: RegisterRequest): Result<AuthResponse> {
        return executeWithRetry {
            client.post("$baseUrl/auth/register") {
                contentType(ContentType.Application.Json)
                setBody(userData)
            }.body()
        }
    }
    
    suspend fun getUserProfile(): Result<User> {
        return executeWithRetry {
            client.get("$baseUrl/user/profile") {
                // Add authentication header
            }.body()
        }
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