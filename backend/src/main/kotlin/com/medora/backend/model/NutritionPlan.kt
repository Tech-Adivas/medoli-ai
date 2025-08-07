package com.medora.backend.model

import jakarta.persistence.*
import java.time.LocalDateTime

@Entity
@Table(name = "nutrition_plans")
data class NutritionPlan(
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    val id: Long? = null,
    
    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "patient_id", nullable = false)
    val patient: User,
    
    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "nutritionist_id")
    val nutritionist: User? = null,
    
    @Column(name = "plan_name", nullable = false)
    val planName: String,
    
    @Column(name = "plan_date", nullable = false)
    val planDate: LocalDateTime = LocalDateTime.now(),
    
    @Column(name = "valid_until")
    val validUntil: LocalDateTime? = null,
    
    @Column(name = "health_conditions", columnDefinition = "TEXT")
    val healthConditions: String? = null,
    
    @Column(name = "dietary_restrictions", columnDefinition = "TEXT")
    val dietaryRestrictions: String? = null,
    
    @Column(name = "allergies", columnDefinition = "TEXT")
    val allergies: String? = null,
    
    @Column(name = "weight_goal")
    val weightGoal: String? = null,
    
    @Column(name = "calorie_target")
    val calorieTarget: Int? = null,
    
    @Column(name = "is_active", nullable = false)
    val isActive: Boolean = true,
    
    @Column(name = "created_at", nullable = false)
    val createdAt: LocalDateTime = LocalDateTime.now(),
    
    @Column(name = "updated_at")
    val updatedAt: LocalDateTime = LocalDateTime.now(),
    
    @OneToMany(mappedBy = "nutritionPlan", cascade = [CascadeType.ALL], fetch = FetchType.LAZY)
    val meals: MutableList<Meal> = mutableListOf(),
    
    @OneToMany(mappedBy = "nutritionPlan", cascade = [CascadeType.ALL], fetch = FetchType.LAZY)
    val recommendations: MutableList<NutritionRecommendation> = mutableListOf()
)

@Entity
@Table(name = "meals")
data class Meal(
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    val id: Long? = null,
    
    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "nutrition_plan_id", nullable = false)
    val nutritionPlan: NutritionPlan,
    
    @Enumerated(EnumType.STRING)
    @Column(name = "meal_type", nullable = false)
    val mealType: MealType,
    
    @Column(name = "meal_name", nullable = false)
    val mealName: String,
    
    @Column(name = "description", columnDefinition = "TEXT")
    val description: String? = null,
    
    @Column(name = "calories")
    val calories: Int? = null,
    
    @Column(name = "protein_g")
    val proteinG: Double? = null,
    
    @Column(name = "carbs_g")
    val carbsG: Double? = null,
    
    @Column(name = "fat_g")
    val fatG: Double? = null,
    
    @Column(name = "fiber_g")
    val fiberG: Double? = null,
    
    @Column(name = "sodium_mg")
    val sodiumMg: Double? = null,
    
    @Column(name = "preparation_time_minutes")
    val preparationTimeMinutes: Int? = null,
    
    @Column(name = "cooking_instructions", columnDefinition = "TEXT")
    val cookingInstructions: String? = null,
    
    @OneToMany(mappedBy = "meal", cascade = [CascadeType.ALL], fetch = FetchType.LAZY)
    val ingredients: MutableList<Ingredient> = mutableListOf()
)

@Entity
@Table(name = "ingredients")
data class Ingredient(
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    val id: Long? = null,
    
    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "meal_id", nullable = false)
    val meal: Meal,
    
    @Column(name = "ingredient_name", nullable = false)
    val ingredientName: String,
    
    @Column(name = "quantity")
    val quantity: String? = null,
    
    @Column(name = "unit")
    val unit: String? = null,
    
    @Column(name = "calories_per_serving")
    val caloriesPerServing: Int? = null,
    
    @Column(name = "is_optional", nullable = false)
    val isOptional: Boolean = false
)

@Entity
@Table(name = "nutrition_recommendations")
data class NutritionRecommendation(
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    val id: Long? = null,
    
    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "nutrition_plan_id", nullable = false)
    val nutritionPlan: NutritionPlan,
    
    @Column(name = "recommendation_type", nullable = false)
    @Enumerated(EnumType.STRING)
    val recommendationType: RecommendationType,
    
    @Column(name = "title", nullable = false)
    val title: String,
    
    @Column(name = "description", columnDefinition = "TEXT", nullable = false)
    val description: String,
    
    @Column(name = "priority")
    @Enumerated(EnumType.STRING)
    val priority: Priority = Priority.MEDIUM,
    
    @Column(name = "is_implemented", nullable = false)
    val isImplemented: Boolean = false
)

enum class MealType {
    BREAKFAST, LUNCH, DINNER, SNACK, PRE_WORKOUT, POST_WORKOUT
}

enum class RecommendationType {
    DIET, EXERCISE, LIFESTYLE, SUPPLEMENT, HYDRATION, AVOIDANCE
}

enum class Priority {
    LOW, MEDIUM, HIGH, CRITICAL
}

data class NutritionSuggestionResult(
    val nutritionPlan: NutritionPlan,
    val recommendations: List<NutritionRecommendation>
) 