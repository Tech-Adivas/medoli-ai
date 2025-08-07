package com.medora.backend.service

import com.medora.backend.model.SeverityLevel
import com.medora.backend.model.SymptomDetectionResult
import org.springframework.stereotype.Service

@Service
class SymptomDetectionService {

    suspend fun detectSymptoms(
        patientDescription: String,
        language: String = "en"
    ): SymptomDetectionResult {
        // Preprocess text based on language
        val processedText = preprocessText(patientDescription, language)
        
        // Extract symptoms using NLP
        val symptoms = extractSymptoms(processedText, language)
        
        // Determine severity level
        val severityLevel = determineSeverityLevel(symptoms)
        
        // Generate recommendations
        val recommendations = generateRecommendations(symptoms, severityLevel, language)
        
        return SymptomDetectionResult(
            symptoms = symptoms,
            severityLevel = severityLevel,
            recommendations = recommendations
        )
    }

    suspend fun detectSymptomsFromVoice(
        audioText: String,
        language: String
    ): SymptomDetectionResult {
        // Process voice input for rural areas
        val processedText = preprocessVoiceText(audioText, language)
        return detectSymptoms(processedText, language)
    }

    suspend fun translateSymptoms(
        symptoms: List<String>,
        fromLanguage: String,
        toLanguage: String
    ): List<String> {
        // Implement translation for multi-language support
        return symptoms.map { symptom ->
            translateSymptom(symptom, fromLanguage, toLanguage)
        }
    }

    private fun preprocessText(text: String, language: String): String {
        return when (language.lowercase()) {
            "hi" -> preprocessHindiText(text)
            "ta" -> preprocessTamilText(text)
            "te" -> preprocessTeluguText(text)
            "bn" -> preprocessBengaliText(text)
            "mr" -> preprocessMarathiText(text)
            "gu" -> preprocessGujaratiText(text)
            "kn" -> preprocessKannadaText(text)
            "ml" -> preprocessMalayalamText(text)
            "pa" -> preprocessPunjabiText(text)
            "or" -> preprocessOdiaText(text)
            "as" -> preprocessAssameseText(text)
            else -> preprocessEnglishText(text)
        }
    }

    private fun preprocessEnglishText(text: String): String {
        return text.lowercase()
            .replace(Regex("[^a-zA-Z\\s]"), " ")
            .replace(Regex("\\s+"), " ")
            .trim()
    }

    private fun preprocessHindiText(text: String): String {
        // Implement Hindi text preprocessing
        return text.trim()
    }

    private fun preprocessTamilText(text: String): String {
        // Implement Tamil text preprocessing
        return text.trim()
    }

    private fun preprocessTeluguText(text: String): String {
        // Implement Telugu text preprocessing
        return text.trim()
    }

    private fun preprocessBengaliText(text: String): String {
        // Implement Bengali text preprocessing
        return text.trim()
    }

    private fun preprocessMarathiText(text: String): String {
        // Implement Marathi text preprocessing
        return text.trim()
    }

    private fun preprocessGujaratiText(text: String): String {
        // Implement Gujarati text preprocessing
        return text.trim()
    }

    private fun preprocessKannadaText(text: String): String {
        // Implement Kannada text preprocessing
        return text.trim()
    }

    private fun preprocessMalayalamText(text: String): String {
        // Implement Malayalam text preprocessing
        return text.trim()
    }

    private fun preprocessPunjabiText(text: String): String {
        // Implement Punjabi text preprocessing
        return text.trim()
    }

    private fun preprocessOdiaText(text: String): String {
        // Implement Odia text preprocessing
        return text.trim()
    }

    private fun preprocessAssameseText(text: String): String {
        // Implement Assamese text preprocessing
        return text.trim()
    }

    private fun preprocessVoiceText(audioText: String, language: String): String {
        // Process voice input specifically for rural areas
        // Handle common speech patterns and local dialects
        return preprocessText(audioText, language)
    }

    private fun extractSymptoms(text: String, language: String): List<String> {
        val symptoms = mutableListOf<String>()
        
        // Define symptom keywords for different languages
        val symptomKeywords = getSymptomKeywords(language)
        
        symptomKeywords.forEach { (symptom, keywords) ->
            if (keywords.any { text.contains(it) }) {
                symptoms.add(symptom)
            }
        }
        
        return symptoms.distinct()
    }

    private fun getSymptomKeywords(language: String): Map<String, List<String>> {
        return when (language.lowercase()) {
            "hi" -> getHindiSymptomKeywords()
            "ta" -> getTamilSymptomKeywords()
            "te" -> getTeluguSymptomKeywords()
            "bn" -> getBengaliSymptomKeywords()
            "mr" -> getMarathiSymptomKeywords()
            "gu" -> getGujaratiSymptomKeywords()
            "kn" -> getKannadaSymptomKeywords()
            "ml" -> getMalayalamSymptomKeywords()
            "pa" -> getPunjabiSymptomKeywords()
            "or" -> getOdiaSymptomKeywords()
            "as" -> getAssameseSymptomKeywords()
            else -> getEnglishSymptomKeywords()
        }
    }

    private fun getEnglishSymptomKeywords(): Map<String, List<String>> {
        return mapOf(
            "headache" to listOf("headache", "head pain", "migraine", "head ache"),
            "fever" to listOf("fever", "temperature", "hot", "burning"),
            "cough" to listOf("cough", "coughing", "dry cough", "wet cough"),
            "chest pain" to listOf("chest pain", "chest discomfort", "heart pain"),
            "shortness of breath" to listOf("shortness of breath", "breathing difficulty", "dyspnea"),
            "nausea" to listOf("nausea", "sick", "queasy", "vomiting"),
            "fatigue" to listOf("fatigue", "tired", "exhausted", "weak"),
            "joint pain" to listOf("joint pain", "arthritis", "bone pain"),
            "abdominal pain" to listOf("abdominal pain", "stomach pain", "belly pain"),
            "dizziness" to listOf("dizziness", "vertigo", "lightheaded")
        )
    }

    private fun getHindiSymptomKeywords(): Map<String, List<String>> {
        return mapOf(
            "headache" to listOf("सिरदर्द", "दर्द", "माइग्रेन"),
            "fever" to listOf("बुखार", "तेज", "ज्वर"),
            "cough" to listOf("खांसी", "कफ"),
            "chest pain" to listOf("छाती में दर्द", "दिल में दर्द"),
            "shortness of breath" to listOf("सांस लेने में तकलीफ", "सांस फूलना"),
            "nausea" to listOf("मतली", "उल्टी", "जी मिचलाना"),
            "fatigue" to listOf("थकान", "कमजोरी", "आलस्य"),
            "joint pain" to listOf("जोड़ों में दर्द", "हड्डी में दर्द"),
            "abdominal pain" to listOf("पेट में दर्द", "पेट दर्द"),
            "dizziness" to listOf("चक्कर", "सिर घूमना")
        )
    }

    private fun getTamilSymptomKeywords(): Map<String, List<String>> {
        return mapOf(
            "headache" to listOf("தலைவலி", "மயக்கம"),
            "fever" to listOf("காய்ச்சல்", "ஜ்வரம்"),
            "cough" to listOf("இருமல்", "காசம்"),
            "chest pain" to listOf("மார்பு வலி", "இதய வலி"),
            "shortness of breath" to listOf("மூச்சு திணறல்", "சுவாச பிரச்சினை"),
            "nausea" to listOf("வாந்தி", "குமட்டல்"),
            "fatigue" to listOf("சோர்வு", "வலுவின்மை"),
            "joint pain" to listOf("மூட்டு வலி", "எலும்பு வலி"),
            "abdominal pain" to listOf("வயிற்று வலி", "உதர வலி"),
            "dizziness" to listOf("தலைச்சுற்றல்", "மயக்கம்")
        )
    }

    private fun getTeluguSymptomKeywords(): Map<String, List<String>> {
        return mapOf(
            "headache" to listOf("తలనొప్పి", "మైగ్రేన్"),
            "fever" to listOf("జ్వరం", "కష్టం"),
            "cough" to listOf("దగ్గు", "కఫం"),
            "chest pain" to listOf("ఛాతీ నొప్పి", "గుండె నొప్పి"),
            "shortness of breath" to listOf("ఊపిరి తీసుకోవడంలో ఇబ్బంది", "ఊపిరి తీసుకోవడం కష్టం"),
            "nausea" to listOf("వాంతి", "వికారం"),
            "fatigue" to listOf("అలసట", "బలహీనత"),
            "joint pain" to listOf("కీళ్ళ నొప్పి", "ఎముకల నొప్పి"),
            "abdominal pain" to listOf("ఉదర నొప్పి", "కడుపు నొప్పి"),
            "dizziness" to listOf("తల తిరగడం", "మైమరపు")
        )
    }

    // Add other language symptom keywords...
    private fun getBengaliSymptomKeywords(): Map<String, List<String>> = emptyMap()
    private fun getMarathiSymptomKeywords(): Map<String, List<String>> = emptyMap()
    private fun getGujaratiSymptomKeywords(): Map<String, List<String>> = emptyMap()
    private fun getKannadaSymptomKeywords(): Map<String, List<String>> = emptyMap()
    private fun getMalayalamSymptomKeywords(): Map<String, List<String>> = emptyMap()
    private fun getPunjabiSymptomKeywords(): Map<String, List<String>> = emptyMap()
    private fun getOdiaSymptomKeywords(): Map<String, List<String>> = emptyMap()
    private fun getAssameseSymptomKeywords(): Map<String, List<String>> = emptyMap()

    private fun determineSeverityLevel(symptoms: List<String>): SeverityLevel {
        val criticalSymptoms = listOf("chest pain", "shortness of breath", "severe bleeding")
        val severeSymptoms = listOf("high fever", "severe pain", "vomiting blood")
        val moderateSymptoms = listOf("persistent cough", "mild fever", "headache")
        
        return when {
            symptoms.any { it in criticalSymptoms } -> SeverityLevel.CRITICAL
            symptoms.any { it in severeSymptoms } -> SeverityLevel.SEVERE
            symptoms.any { it in moderateSymptoms } -> SeverityLevel.MODERATE
            else -> SeverityLevel.MILD
        }
    }

    private fun generateRecommendations(
        symptoms: List<String>,
        severityLevel: SeverityLevel,
        language: String
    ): List<String> {
        val recommendations = mutableListOf<String>()
        
        when (severityLevel) {
            SeverityLevel.CRITICAL -> {
                recommendations.add(translateRecommendation("Seek immediate emergency medical attention", language))
                recommendations.add(translateRecommendation("Call emergency services immediately", language))
            }
            SeverityLevel.SEVERE -> {
                recommendations.add(translateRecommendation("Consult a doctor within 24 hours", language))
                recommendations.add(translateRecommendation("Monitor symptoms closely", language))
            }
            SeverityLevel.MODERATE -> {
                recommendations.add(translateRecommendation("Schedule a doctor appointment soon", language))
                recommendations.add(translateRecommendation("Rest and monitor symptoms", language))
            }
            else -> {
                recommendations.add(translateRecommendation("Continue monitoring symptoms", language))
                recommendations.add(translateRecommendation("Maintain healthy lifestyle", language))
            }
        }
        
        return recommendations
    }

    private fun translateRecommendation(recommendation: String, language: String): String {
        // Implement translation logic
        return recommendation
    }

    private fun translateSymptom(symptom: String, fromLanguage: String, toLanguage: String): String {
        // Implement symptom translation
        return symptom
    }
} 