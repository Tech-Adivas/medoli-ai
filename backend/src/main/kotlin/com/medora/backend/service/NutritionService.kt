package com.medora.backend.service

import com.medora.backend.model.*
import org.springframework.stereotype.Service

@Service
class NutritionService {

    suspend fun generatePersonalizedNutritionPlan(
        patientId: Long,
        healthConditions: List<String>,
        dietaryRestrictions: List<String>,
        allergies: List<String>
    ): NutritionSuggestionResult {
        
        // Create nutrition plan based on health conditions
        val nutritionPlan = createNutritionPlan(patientId, healthConditions, dietaryRestrictions, allergies)
        
        // Generate recommendations
        val recommendations = generateNutritionRecommendations(healthConditions, dietaryRestrictions, allergies)
        
        return NutritionSuggestionResult(
            nutritionPlan = nutritionPlan,
            recommendations = recommendations
        )
    }

    suspend fun generateNutritionSuggestionsForRuralAreas(
        patientId: Long,
        availableFoods: List<String>,
        healthConditions: List<String>
    ): RuralNutritionSuggestion {
        
        // Generate nutrition suggestions using locally available foods
        val localFoodSuggestions = generateLocalFoodSuggestions(availableFoods, healthConditions)
        
        // Create affordable meal plans
        val affordableMeals = createAffordableMealPlan(availableFoods, healthConditions)
        
        return RuralNutritionSuggestion(
            localFoodSuggestions = localFoodSuggestions,
            affordableMeals = affordableMeals,
            recommendations = generateRuralNutritionRecommendations(healthConditions)
        )
    }

    private fun createNutritionPlan(
        patientId: Long,
        healthConditions: List<String>,
        dietaryRestrictions: List<String>,
        allergies: List<String>
    ): NutritionPlan {
        
        val planName = generatePlanName(healthConditions)
        val validUntil = java.time.LocalDateTime.now().plusMonths(3)
        
        return NutritionPlan(
            patient = User(
                id = patientId,
                username = "placeholder",
                password = "placeholder",
                email = "placeholder@example.com",
                fullName = "Placeholder Name",
                role = Role.PATIENT
            ),
            planName = planName,
            validUntil = validUntil,
            healthConditions = healthConditions.joinToString(", "),
            dietaryRestrictions = dietaryRestrictions.joinToString(", "),
            allergies = allergies.joinToString(", ")
        )
    }

    private fun generatePlanName(healthConditions: List<String>): String {
        return when {
            healthConditions.any { it.contains("diabetes", ignoreCase = true) } -> "Diabetes Management Plan"
            healthConditions.any { it.contains("hypertension", ignoreCase = true) } -> "Hypertension Management Plan"
            healthConditions.any { it.contains("obesity", ignoreCase = true) } -> "Weight Management Plan"
            healthConditions.any { it.contains("anemia", ignoreCase = true) } -> "Iron-Rich Nutrition Plan"
            healthConditions.any { it.contains("heart", ignoreCase = true) } -> "Heart-Healthy Nutrition Plan"
            else -> "General Health Nutrition Plan"
        }
    }

    private fun generateNutritionRecommendations(
        healthConditions: List<String>,
        dietaryRestrictions: List<String>,
        allergies: List<String>
    ): List<NutritionRecommendation> {
        val recommendations = mutableListOf<NutritionRecommendation>()
        
        // Diabetes recommendations
        if (healthConditions.any { it.contains("diabetes", ignoreCase = true) }) {
            recommendations.add(
                NutritionRecommendation(
                    nutritionPlan = NutritionPlan(
                        patient = User(id = 0, username = "dummy", password = "dummy", email = "dummy@dummy.com", fullName = "Dummy", role = Role.PATIENT),
                        planName = "Dummy Plan"
                    ),
                    recommendationType = RecommendationType.DIET,
                    title = "Low Glycemic Index Foods",
                    description = "Include foods with low glycemic index like whole grains, legumes, and non-starchy vegetables",
                    priority = Priority.HIGH
                )
            )
            recommendations.add(
                NutritionRecommendation(
                    nutritionPlan = NutritionPlan(
                        patient = User(id = 0, username = "dummy", password = "dummy", email = "dummy@dummy.com", fullName = "Dummy", role = Role.PATIENT),
                        planName = "Dummy Plan"
                    ),
                    recommendationType = RecommendationType.LIFESTYLE,
                    title = "Regular Meal Timing",
                    description = "Eat meals at regular intervals to maintain stable blood sugar levels",
                    priority = Priority.HIGH
                )
            )
        }
        
        // Hypertension recommendations
        if (healthConditions.any { it.contains("hypertension", ignoreCase = true) }) {
            recommendations.add(
                NutritionRecommendation(
                    nutritionPlan = NutritionPlan(
                        patient = User(id = 0, username = "dummy", password = "dummy", email = "dummy@dummy.com", fullName = "Dummy", role = Role.PATIENT),
                        planName = "Dummy Plan"
                    ),
                    recommendationType = RecommendationType.DIET,
                    title = "Low Sodium Diet",
                    description = "Reduce salt intake and avoid processed foods high in sodium",
                    priority = Priority.HIGH
                )
            )
            recommendations.add(
                NutritionRecommendation(
                    nutritionPlan = NutritionPlan(
                        patient = User(id = 0, username = "dummy", password = "dummy", email = "dummy@dummy.com", fullName = "Dummy", role = Role.PATIENT),
                        planName = "Dummy Plan"
                    ),
                    recommendationType = RecommendationType.DIET,
                    title = "Potassium-Rich Foods",
                    description = "Include potassium-rich foods like bananas, spinach, and sweet potatoes",
                    priority = Priority.MEDIUM
                )
            )
        }
        
        // Anemia recommendations
        if (healthConditions.any { it.contains("anemia", ignoreCase = true) }) {
            recommendations.add(
                NutritionRecommendation(
                    nutritionPlan = NutritionPlan(
                        patient = User(id = 0, username = "dummy", password = "dummy", email = "dummy@dummy.com", fullName = "Dummy", role = Role.PATIENT),
                        planName = "Dummy Plan"
                    ),
                    recommendationType = RecommendationType.DIET,
                    title = "Iron-Rich Foods",
                    description = "Include iron-rich foods like spinach, lentils, and lean meats",
                    priority = Priority.HIGH
                )
            )
            recommendations.add(
                NutritionRecommendation(
                    nutritionPlan = NutritionPlan(
                        patient = User(id = 0, username = "dummy", password = "dummy", email = "dummy@dummy.com", fullName = "Dummy", role = Role.PATIENT),
                        planName = "Dummy Plan"
                    ),
                    recommendationType = RecommendationType.SUPPLEMENT,
                    title = "Vitamin C with Iron",
                    description = "Consume vitamin C-rich foods with iron-rich foods to enhance absorption",
                    priority = Priority.MEDIUM
                )
            )
        }
        
        // General health recommendations
        recommendations.add(
            NutritionRecommendation(
                nutritionPlan = NutritionPlan(
                    patient = User(id = 0, username = "dummy", password = "dummy", email = "dummy@dummy.com", fullName = "Dummy", role = Role.PATIENT),
                    planName = "Dummy Plan"
                ),
                recommendationType = RecommendationType.HYDRATION,
                title = "Adequate Water Intake",
                description = "Drink at least 8 glasses of water daily",
                priority = Priority.MEDIUM
            )
        )
        
        recommendations.add(
            NutritionRecommendation(
                nutritionPlan = NutritionPlan(
                    patient = User(id = 0, username = "dummy", password = "dummy", email = "dummy@dummy.com", fullName = "Dummy", role = Role.PATIENT),
                    planName = "Dummy Plan"
                ),
                recommendationType = RecommendationType.EXERCISE,
                title = "Regular Physical Activity",
                description = "Engage in at least 30 minutes of moderate physical activity daily",
                priority = Priority.MEDIUM
            )
        )
        
        return recommendations
    }

    private fun generateLocalFoodSuggestions(
        availableFoods: List<String>,
        healthConditions: List<String>
    ): List<LocalFoodSuggestion> {
        val suggestions = mutableListOf<LocalFoodSuggestion>()
        
        // Diabetes-friendly local foods
        if (healthConditions.any { it.contains("diabetes", ignoreCase = true) }) {
            val diabetesFriendlyFoods = availableFoods.filter { food ->
                food.contains("dal", ignoreCase = true) ||
                food.contains("sabzi", ignoreCase = true) ||
                food.contains("roti", ignoreCase = true) ||
                food.contains("curd", ignoreCase = true)
            }
            
            suggestions.add(
                LocalFoodSuggestion(
                    healthCondition = "Diabetes",
                    recommendedFoods = diabetesFriendlyFoods,
                    avoidFoods = listOf("sugar", "sweet", "rice", "potato"),
                    preparationTips = "Use less oil and avoid deep frying"
                )
            )
        }
        
        // Hypertension-friendly local foods
        if (healthConditions.any { it.contains("hypertension", ignoreCase = true) }) {
            val hypertensionFriendlyFoods = availableFoods.filter { food ->
                food.contains("dal", ignoreCase = true) ||
                food.contains("sabzi", ignoreCase = true) ||
                food.contains("fruits", ignoreCase = true)
            }
            
            suggestions.add(
                LocalFoodSuggestion(
                    healthCondition = "Hypertension",
                    recommendedFoods = hypertensionFriendlyFoods,
                    avoidFoods = listOf("pickle", "papad", "namkeen", "salt"),
                    preparationTips = "Use minimal salt and avoid pickled foods"
                )
            )
        }
        
        return suggestions
    }

    private fun createAffordableMealPlan(
        availableFoods: List<String>,
        healthConditions: List<String>
    ): List<AffordableMeal> {
        val meals = mutableListOf<AffordableMeal>()
        
        // Breakfast options
        meals.add(
            AffordableMeal(
                mealType = MealType.BREAKFAST,
                mealName = "Dal Roti",
                description = "Simple and nutritious breakfast with lentils and whole wheat bread",
                calories = 300,
                cost = 15.0,
                ingredients = listOf("dal", "roti", "onion", "tomato"),
                preparationTime = 20
            )
        )
        
        // Lunch options
        meals.add(
            AffordableMeal(
                mealType = MealType.LUNCH,
                mealName = "Sabzi Roti",
                description = "Vegetable curry with whole wheat bread",
                calories = 400,
                cost = 25.0,
                ingredients = listOf("sabzi", "roti", "dal", "rice"),
                preparationTime = 30
            )
        )
        
        // Dinner options
        meals.add(
            AffordableMeal(
                mealType = MealType.DINNER,
                mealName = "Khichdi",
                description = "Rice and lentil porridge - easy to digest",
                calories = 350,
                cost = 20.0,
                ingredients = listOf("rice", "dal", "vegetables"),
                preparationTime = 25
            )
        )
        
        return meals
    }

    private fun generateRuralNutritionRecommendations(healthConditions: List<String>): List<String> {
        val recommendations = mutableListOf<String>()
        
        recommendations.add("Use locally available seasonal vegetables")
        recommendations.add("Include traditional grains like millets and jowar")
        recommendations.add("Use minimal oil and avoid deep frying")
        recommendations.add("Include protein-rich foods like dal and curd")
        recommendations.add("Stay hydrated with clean water")
        
        if (healthConditions.any { it.contains("diabetes", ignoreCase = true) }) {
            recommendations.add("Avoid sweets and sugary foods")
            recommendations.add("Use jaggery instead of sugar when needed")
        }
        
        if (healthConditions.any { it.contains("hypertension", ignoreCase = true) }) {
            recommendations.add("Reduce salt intake in cooking")
            recommendations.add("Avoid pickled and preserved foods")
        }
        
        return recommendations
    }
}

data class RuralNutritionSuggestion(
    val localFoodSuggestions: List<LocalFoodSuggestion>,
    val affordableMeals: List<AffordableMeal>,
    val recommendations: List<String>
)

data class LocalFoodSuggestion(
    val healthCondition: String,
    val recommendedFoods: List<String>,
    val avoidFoods: List<String>,
    val preparationTips: String
)

data class AffordableMeal(
    val mealType: MealType,
    val mealName: String,
    val description: String,
    val calories: Int,
    val cost: Double,
    val ingredients: List<String>,
    val preparationTime: Int
) 