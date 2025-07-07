package com.medora.ai.services

import com.medora.ai.model.*
import kotlinx.coroutines.delay
import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory
import retrofit2.http.*
import okhttp3.MultipartBody
import okhttp3.RequestBody

interface MedoraApiInterface {
    @POST("api/conversation/chat")
    suspend fun sendMessage(@Body request: ChatRequest): ChatResponse
    
    @Multipart
    @POST("api/medical-ai/analyze-image")
    suspend fun analyzeImage(
        @Part file: MultipartBody.Part,
        @Part("reportType") reportType: RequestBody,
        @Part("patientId") patientId: RequestBody,
        @Part("language") language: RequestBody
    ): MedicalImageAnalysisResponse
    
    @GET("api/medical-ai/health-tips")
    suspend fun getHealthTips(@Query("language") language: String): List<HealthTip>
    
    @GET("api/medical-ai/emergency-contacts")
    suspend fun getEmergencyContacts(
        @Query("village") village: String,
        @Query("district") district: String,
        @Query("state") state: String
    ): List<EmergencyContact>
}

data class ChatRequest(
    val message: String,
    val language: String,
    val context: Map<String, Any> = emptyMap()
)

class ApiService {
    private val baseUrl = "http://10.0.2.2:8000/"
    
    private val retrofit = Retrofit.Builder()
        .baseUrl(baseUrl)
        .addConverterFactory(GsonConverterFactory.create())
        .build()
    
    private val api = retrofit.create(MedoraApiInterface::class.java)
    
    suspend fun sendChatMessage(message: String, language: String): ChatResponse {
        return try {
            val request = ChatRequest(message, language)
            api.sendMessage(request)
        } catch (e: Exception) {
            ChatResponse("I'm sorry, I couldn't process your request right now.", 0.0f, language)
        }
    }
    
    suspend fun analyzeMedicalImage(imageUri: String, analysisType: String): MedicalImageAnalysisResponse {
        delay(2000)
        return MedicalImageAnalysisResponse(
            analysis = "Sample medical analysis for $analysisType",
            confidence = 0.85f,
            severity = "moderate",
            recommendations = listOf(
                "Consult with a healthcare professional",
                "Monitor symptoms closely",
                "Follow up in 2 weeks"
            )
        )
    }
    
    suspend fun getHealthMetrics(): List<HealthMetric> {
        delay(1000)
        return listOf(
            HealthMetric(
                id = "1",
                name = "Blood Pressure",
                value = "120/80",
                unit = "mmHg",
                status = "normal",
                timestamp = System.currentTimeMillis(),
                description = "Normal blood pressure reading"
            ),
            HealthMetric(
                id = "2",
                name = "Heart Rate",
                value = "72",
                unit = "bpm",
                status = "normal",
                timestamp = System.currentTimeMillis(),
                description = "Resting heart rate"
            ),
            HealthMetric(
                id = "3",
                name = "Temperature",
                value = "98.6",
                unit = "°F",
                status = "normal",
                timestamp = System.currentTimeMillis(),
                description = "Body temperature"
            )
        )
    }
    
    suspend fun getRecentAnalyses(): List<MedicalAnalysis> {
        delay(1000)
        return listOf(
            MedicalAnalysis(
                id = "1",
                type = "X-Ray",
                result = "Chest X-ray shows normal lung fields",
                confidence = 0.92f,
                severity = "normal",
                recommendations = listOf("No immediate action required"),
                timestamp = System.currentTimeMillis() - 86400000
            )
        )
    }
    
    suspend fun getHealthTips(language: String): List<HealthTip> {
        return try {
            api.getHealthTips(language)
        } catch (e: Exception) {
            getDefaultHealthTips(language)
        }
    }
    
    suspend fun getEmergencyContacts(): List<EmergencyContact> {
        return try {
            api.getEmergencyContacts("", "", "")
        } catch (e: Exception) {
            getDefaultEmergencyContacts()
        }
    }
    
    private fun getDefaultHealthTips(language: String): List<HealthTip> {
        return when (language) {
            "hi" -> listOf(
                HealthTip("स्वच्छ पानी पिएं", "हमेशा उबला या फ़िल्टर किया हुआ पानी पिएं", "स्वच्छता"),
                HealthTip("नियमित व्यायाम करें", "रोज कम से कम 30 मिनट पैदल चलें", "व्यायाम")
            )
            else -> listOf(
                HealthTip("Drink Clean Water", "Always drink boiled or filtered water", "Hygiene"),
                HealthTip("Exercise Regularly", "Walk for at least 30 minutes daily", "Exercise")
            )
        }
    }
    
    private fun getDefaultEmergencyContacts(): List<EmergencyContact> {
        return listOf(
            EmergencyContact("Ambulance", "108", "emergency"),
            EmergencyContact("Police", "100", "emergency"),
            EmergencyContact("Fire", "101", "emergency")
        )
    }
}
