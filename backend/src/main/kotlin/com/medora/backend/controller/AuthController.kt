package com.medora.backend.controller

import com.medora.backend.model.User
import com.medora.backend.model.Role
import com.medora.backend.repository.UserRepository
import com.medora.backend.security.JwtUtil
import org.springframework.http.ResponseEntity
import org.springframework.security.crypto.password.PasswordEncoder
import org.springframework.web.bind.annotation.*
import java.time.LocalDateTime

@RestController
@RequestMapping("/api/auth")
@CrossOrigin(origins = ["*"])
class AuthController(
    private val userRepository: UserRepository,
    private val jwtUtil: JwtUtil,
    private val passwordEncoder: PasswordEncoder
) {

    @PostMapping("/login")
    suspend fun login(@RequestBody request: LoginRequest): ResponseEntity<AuthResponse> {
        try {
            // Check for demo credentials first
            if (request.email == "demo@medora.ai" && request.password == "demo123") {
                val demoUser = User(
                    id = 1L,
                    username = "demo",
                    password = passwordEncoder.encode("demo123"),
                    email = "demo@medora.ai",
                    fullName = "Demo User",
                    role = Role.PATIENT,
                    isActive = true,
                    isVerified = true,
                    preferredLanguage = "en",
                    createdAt = LocalDateTime.now(),
                    updatedAt = LocalDateTime.now()
                )
                
                // Save demo user if not exists
                val existingUser = userRepository.findByEmail("demo@medora.ai")
                val user = existingUser ?: userRepository.save(demoUser)
                
                val token = jwtUtil.generateToken(
                    mapOf("userId" to user.id.toString()),
                    org.springframework.security.core.userdetails.User.builder()
                        .username(user.email)
                        .password(user.password)
                        .roles(user.role.name)
                        .build()
                )
                
                return ResponseEntity.ok(AuthResponse(
                    token = token,
                    email = user.email,
                    roles = listOf(user.role.name),
                    error = null
                ))
            }
            
            // Check for regular user
            val user = userRepository.findByEmail(request.email)
            if (user != null && passwordEncoder.matches(request.password, user.password)) {
                val token = jwtUtil.generateToken(
                    mapOf("userId" to user.id.toString()),
                    org.springframework.security.core.userdetails.User.builder()
                        .username(user.email)
                        .password(user.password)
                        .roles(user.role.name)
                        .build()
                )
                
                return ResponseEntity.ok(AuthResponse(
                    token = token,
                    email = user.email,
                    roles = listOf(user.role.name),
                    error = null
                ))
            }
            
            return ResponseEntity.badRequest().body(AuthResponse(
                token = null,
                email = null,
                roles = null,
                error = "Invalid credentials"
            ))
            
        } catch (e: Exception) {
            return ResponseEntity.badRequest().body(AuthResponse(
                token = null,
                email = null,
                roles = null,
                error = "Login failed: ${e.message}"
            ))
        }
    }

    @PostMapping("/register")
    suspend fun register(@RequestBody request: RegisterRequest): ResponseEntity<AuthResponse> {
        try {
            // Check if user already exists
            val existingUser = userRepository.findByEmail(request.email)
            if (existingUser != null) {
                return ResponseEntity.badRequest().body(AuthResponse(
                    token = null,
                    email = null,
                    roles = null,
                    error = "User already exists"
                ))
            }
            
            val user = User(
                username = request.username,
                password = passwordEncoder.encode(request.password),
                email = request.email,
                fullName = request.fullName,
                role = request.role ?: Role.PATIENT,
                phoneNumber = request.phoneNumber,
                village = request.village,
                district = request.district,
                state = request.state,
                preferredLanguage = request.preferredLanguage ?: "en",
                isActive = true,
                isVerified = false,
                createdAt = LocalDateTime.now(),
                updatedAt = LocalDateTime.now()
            )
            
            val savedUser = userRepository.save(user)
            
            val token = jwtUtil.generateToken(
                mapOf("userId" to savedUser.id.toString()),
                org.springframework.security.core.userdetails.User.builder()
                    .username(savedUser.email)
                    .password(savedUser.password)
                    .roles(savedUser.role.name)
                    .build()
            )
            
            return ResponseEntity.ok(AuthResponse(
                token = token,
                email = savedUser.email,
                roles = listOf(savedUser.role.name),
                error = null
            ))
            
        } catch (e: Exception) {
            return ResponseEntity.badRequest().body(AuthResponse(
                token = null,
                email = null,
                roles = null,
                error = "Registration failed: ${e.message}"
            ))
        }
    }
}

data class LoginRequest(
    val email: String,
    val password: String
)

data class RegisterRequest(
    val username: String,
    val email: String,
    val password: String,
    val fullName: String,
    val role: Role? = null,
    val phoneNumber: String? = null,
    val village: String? = null,
    val district: String? = null,
    val state: String? = null,
    val preferredLanguage: String? = null
)

data class AuthResponse(
    val token: String?,
    val email: String?,
    val roles: List<String>?,
    val error: String? = null
) 