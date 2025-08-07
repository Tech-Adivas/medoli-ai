package com.medora.backend.model

data class BloodTestAnalysisResult(
    val analysis: String,
    val recommendations: List<String>
) 