package com.medora.backend.controller

import com.medora.backend.model.*
import com.medora.backend.service.MedicalAIService
import com.medora.backend.service.MedicalReportService
import org.springframework.http.ResponseEntity
import org.springframework.web.bind.annotation.*
import org.springframework.web.multipart.MultipartFile
import com.medora.backend.model.SymptomDetectionResult
import com.medora.backend.model.NutritionSuggestionResult

@RestController
@RequestMapping("/api/medical-ai")
@CrossOrigin(origins = ["*"])
class MedicalAIController(
    private val medicalAIService: MedicalAIService,
    private val medicalReportService: MedicalReportService
) {

    /**
     * Analyze medical images (X-Ray, ECG, etc.)
     */
    @PostMapping("/analyze-image")
    suspend fun analyzeMedicalImage(
        @RequestParam("file") file: MultipartFile,
        @RequestParam("reportType") reportType: ReportType,
        @RequestParam("patientId") patientId: Long,
        @RequestParam("language", defaultValue = "en") language: String
    ): ResponseEntity<MedicalImageAnalysisResult> {
        try {
            val result = medicalAIService.analyzeMedicalImage(file, reportType, patientId)
            return ResponseEntity.ok(result)
        } catch (e: Exception) {
            return ResponseEntity.badRequest().build()
        }
    }

    /**
     * Detect symptoms from text description
     */
    @PostMapping("/detect-symptoms")
    suspend fun detectSymptoms(
        @RequestBody request: SymptomDetectionRequest
    ): ResponseEntity<SymptomDetectionResult> {
        try {
            val result = medicalAIService.detectSymptoms(
                request.description,
                request.language
            )
            return ResponseEntity.ok(result)
        } catch (e: Exception) {
            return ResponseEntity.badRequest().build()
        }
    }

    /**
     * Categorize symptoms by severity
     */
    @PostMapping("/categorize-symptoms")
    suspend fun categorizeSymptoms(
        @RequestBody request: SymptomCategorizationRequest
    ): ResponseEntity<SymptomCategorizationResult> {
        try {
            val result = medicalAIService.categorizeSymptoms(request.symptoms)
            return ResponseEntity.ok(result)
        } catch (e: Exception) {
            return ResponseEntity.badRequest().build()
        }
    }

    /**
     * Generate nutrition suggestions
     */
    @PostMapping("/nutrition-suggestions")
    suspend fun generateNutritionSuggestions(
        @RequestBody request: NutritionSuggestionRequest
    ): ResponseEntity<NutritionSuggestionResult> {
        try {
            val medicalReports = request.reportIds.mapNotNull { 
                medicalReportService.getMedicalReportById(it) 
            }
            val result = medicalAIService.generateNutritionSuggestions(
                request.patientId,
                medicalReports
            )
            return ResponseEntity.ok(result)
        } catch (e: Exception) {
            return ResponseEntity.badRequest().build()
        }
    }

    /**
     * Analyze blood test results
     */
    @PostMapping("/analyze-blood-test")
    suspend fun analyzeBloodTestResults(
        @RequestBody request: BloodTestAnalysisRequest
    ): ResponseEntity<BloodTestAnalysisResult> {
        try {
            val result = medicalAIService.analyzeBloodTestResults(request.testResults)
            return ResponseEntity.ok(result)
        } catch (e: Exception) {
            return ResponseEntity.badRequest().build()
        }
    }

    /**
     * Process voice input for rural areas
     */
    @PostMapping("/process-voice")
    suspend fun processVoiceInput(
        @RequestParam("audioFile") audioFile: MultipartFile,
        @RequestParam("language") language: String
    ): ResponseEntity<VoiceProcessingResult> {
        try {
            val result = medicalAIService.processVoiceInput(audioFile, language)
            return ResponseEntity.ok(result)
        } catch (e: Exception) {
            return ResponseEntity.badRequest().build()
        }
    }

    /**
     * Get supported languages
     */
    @GetMapping("/supported-languages")
    suspend fun getSupportedLanguages(): ResponseEntity<List<LanguageInfo>> {
        val languages = listOf(
            LanguageInfo("en", "English", "English"),
            LanguageInfo("hi", "हिंदी", "Hindi"),
            LanguageInfo("ta", "தமிழ்", "Tamil"),
            LanguageInfo("te", "తెలుగు", "Telugu"),
            LanguageInfo("bn", "বাংলা", "Bengali"),
            LanguageInfo("mr", "मराठी", "Marathi"),
            LanguageInfo("gu", "ગુજરાતી", "Gujarati"),
            LanguageInfo("kn", "ಕನ್ನಡ", "Kannada"),
            LanguageInfo("ml", "മലയാളം", "Malayalam"),
            LanguageInfo("pa", "ਪੰਜਾਬੀ", "Punjabi"),
            LanguageInfo("or", "ଓଡ଼ିଆ", "Odia"),
            LanguageInfo("as", "অসমীয়া", "Assamese")
        )
        return ResponseEntity.ok(languages)
    }

    /**
     * Get health tips for rural areas
     */
    @GetMapping("/health-tips")
    suspend fun getHealthTips(
        @RequestParam("language", defaultValue = "en") language: String
    ): ResponseEntity<List<HealthTip>> {
        val tips = when (language.lowercase()) {
            "hi" -> getHindiHealthTips()
            "ta" -> getTamilHealthTips()
            "te" -> getTeluguHealthTips()
            else -> getEnglishHealthTips()
        }
        return ResponseEntity.ok(tips)
    }

    /**
     * Get emergency contact information
     */
    @GetMapping("/emergency-contacts")
    suspend fun getEmergencyContacts(
        @RequestParam("village") village: String,
        @RequestParam("district") district: String,
        @RequestParam("state") state: String
    ): ResponseEntity<EmergencyContacts> {
        val contacts = EmergencyContacts(
            nearestHospital = "Government Hospital, $district",
            ambulanceNumber = "108",
            policeNumber = "100",
            fireNumber = "101",
            localHealthWorker = "Contact local ASHA worker",
            districtHospital = "District Hospital, $district",
            stateHelpline = "104"
        )
        return ResponseEntity.ok(contacts)
    }

    private fun getEnglishHealthTips(): List<HealthTip> {
        return listOf(
            HealthTip("Drink clean water", "Always drink boiled or filtered water to prevent water-borne diseases"),
            HealthTip("Wash hands regularly", "Wash hands with soap before eating and after using toilet"),
            HealthTip("Eat balanced diet", "Include vegetables, fruits, and protein in your daily meals"),
            HealthTip("Exercise regularly", "Walk for at least 30 minutes daily"),
            HealthTip("Get adequate sleep", "Sleep for 7-8 hours every night"),
            HealthTip("Avoid tobacco and alcohol", "These can cause serious health problems"),
            HealthTip("Keep surroundings clean", "Maintain cleanliness to prevent diseases"),
            HealthTip("Get regular checkups", "Visit health center for regular health checkups")
        )
    }

    private fun getHindiHealthTips(): List<HealthTip> {
        return listOf(
            HealthTip("स्वच्छ पानी पिएं", "हमेशा उबला या फ़िल्टर किया हुआ पानी पिएं"),
            HealthTip("नियमित हाथ धोएं", "खाने से पहले और शौच के बाद साबुन से हाथ धोएं"),
            HealthTip("संतुलित आहार लें", "दैनिक भोजन में सब्जियां, फल और प्रोटीन शामिल करें"),
            HealthTip("नियमित व्यायाम करें", "रोज कम से कम 30 मिनट पैदल चलें"),
            HealthTip("पर्याप्त नींद लें", "रोज 7-8 घंटे की नींद लें"),
            HealthTip("तंबाकू और शराब से बचें", "ये गंभीर स्वास्थ्य समस्याएं पैदा कर सकते हैं"),
            HealthTip("आसपास सफाई रखें", "बीमारियों को रोकने के लिए सफाई बनाए रखें"),
            HealthTip("नियमित जांच करवाएं", "नियमित स्वास्थ्य जांच के लिए स्वास्थ्य केंद्र जाएं")
        )
    }

    private fun getTamilHealthTips(): List<HealthTip> {
        return listOf(
            HealthTip("சுத்தமான தண்ணீர் குடியுங்கள்", "நீர்வழி நோய்களைத் தடுக்க சுத்தமான தண்ணீர் குடியுங்கள்"),
            HealthTip("கைகளை தவறாமல் கழுவுங்கள்", "சாப்பிடுவதற்கு முன் கைகளை சோப்புடன் கழுவுங்கள்"),
            HealthTip("சமச்சீர் உணவு உண்ணுங்கள்", "தினசரி உணவில் காய்கறிகள், பழங்கள் சேர்க்குங்கள்"),
            HealthTip("வழக்கமான உடற்பயிற்சி செய்யுங்கள்", "தினமும் குறைந்தது 30 நிமிடம் நடக்குங்கள்"),
            HealthTip("போதுமான தூக்கம் எடுக்குங்கள்", "தினமும் 7-8 மணி நேரம் தூங்குங்கள்"),
            HealthTip("புகையிலை மற்றும் மது விலக்குங்கள்", "இவை கடுமையான உடல்நலப் பிரச்சினைகளை ஏற்படுத்தும்"),
            HealthTip("சுற்றுப்புறத்தை சுத்தமாக வைக்குங்கள்", "நோய்களைத் தடுக்க சுத்தத்தை பராமரிக்குங்கள்"),
            HealthTip("வழக்கமான சோதனைகள் செய்யுங்கள்", "வழக்கமான சுகாதார சோதனைகளுக்கு மருத்துவமனை செல்லுங்கள்")
        )
    }

    private fun getTeluguHealthTips(): List<HealthTip> {
        return listOf(
            HealthTip("చక్కగా ఉన్న నీరు తాగండి", "నీటి వ్యాధులను నిరోధించడానికి ఎప్పుడూ వేడి చేసిన నీరు తాగండి"),
            HealthTip("కళ్ళు తడవకుండా కడగండి", "తినడానికి ముందు మరియు శౌచం తర్వాత సబ్బుతో కళ్ళు కడగండి"),
            HealthTip("సంతులిత ఆహారం తీసుకోండి", "రోజువారీ ఆహారంలో కూరగాయలు, పండ్లు చేర్చండి"),
            HealthTip("క్రమం తప్పకుండా వ్యాయామం చేయండి", "రోజుకు కనీసం 30 నిమిషాలు నడవండి"),
            HealthTip("తగినంత నిద్ర తీసుకోండి", "రోజుకు 7-8 గంటలు నిద్రపోండి"),
            HealthTip("పొగాకు మరియు మద్యం నివారించండి", "ఇవి తీవ్రమైన ఆరోగ్య సమస్యలను కలిగిస్తాయి"),
            HealthTip("చుట్టుపక్కల శుభ్రత ఉంచండి", "వ్యాధులను నిరోధించడానికి శుభ్రతను నిర్వహించండి"),
            HealthTip("క్రమం తప్పకుండా పరీక్షలు చేయండి", "క్రమం తప్పకుండా ఆరోగ్య పరీక్షల కోసం ఆసుపత్రికి వెళ్లండి")
        )
    }
}

// Request and Response data classes
data class SymptomDetectionRequest(
    val description: String,
    val language: String = "en"
)

data class SymptomCategorizationRequest(
    val symptoms: List<String>
)

data class NutritionSuggestionRequest(
    val patientId: Long,
    val reportIds: List<Long>
)

data class BloodTestAnalysisRequest(
    val testResults: List<TestResult>
)

data class LanguageInfo(
    val code: String,
    val nativeName: String,
    val englishName: String
)

data class HealthTip(
    val title: String,
    val description: String
)

data class EmergencyContacts(
    val nearestHospital: String,
    val ambulanceNumber: String,
    val policeNumber: String,
    val fireNumber: String,
    val localHealthWorker: String,
    val districtHospital: String,
    val stateHelpline: String
) 