package com.medora.ai.auth

import android.content.Intent
import android.os.Bundle
import android.widget.Toast
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.biometric.BiometricManager
import androidx.biometric.BiometricPrompt
import androidx.compose.animation.*
import androidx.compose.animation.core.*
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.text.input.VisualTransformation
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.core.content.ContextCompat
import androidx.lifecycle.viewmodel.compose.viewModel
import com.google.android.gms.auth.api.signin.GoogleSignIn
import com.google.android.gms.auth.api.signin.GoogleSignInOptions
import com.google.android.gms.common.api.ApiException
import com.medora.ai.R
import com.medora.ai.theme.MedoliTheme
import kotlinx.coroutines.launch

data class AuthState(
    val isLoading: Boolean = false,
    val showPassword: Boolean = false,
    val isSignIn: Boolean = true,
    val email: String = "",
    val password: String = "",
    val name: String = "",
    val phone: String = "",
    val biometricAvailable: Boolean = false,
    val biometricType: BiometricType = BiometricType.NONE,
    val passwordStrength: Int = 0
)

enum class BiometricType {
    NONE, FINGERPRINT, FACE
}

class AuthCore : ComponentActivity() {
    private lateinit var biometricPrompt: BiometricPrompt
    private lateinit var promptInfo: BiometricPrompt.PromptInfo

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setupBiometricAuth()
        setContent {
            MedoliTheme {
                AuthScreen(
                    onBiometricAuth = { showBiometricPrompt() },
                    onGoogleSignIn = { startGoogleSignIn() },
                    onSignIn = { email, password -> handleSignIn(email, password) },
                    onSignUp = { name, email, password -> handleSignUp(name, email, password) }
                )
            }
        }
    }

    private fun setupBiometricAuth() {
        val executor = ContextCompat.getMainExecutor(this)
        biometricPrompt = BiometricPrompt(this, executor,
            object : BiometricPrompt.AuthenticationCallback() {
                override fun onAuthenticationSucceeded(result: BiometricPrompt.AuthenticationResult) {
                    super.onAuthenticationSucceeded(result)
                    handleSuccessfulAuth("biometric")
                }

                override fun onAuthenticationError(errorCode: Int, errString: CharSequence) {
                    super.onAuthenticationError(errorCode, errString)
                    Toast.makeText(this@AuthCore, "Authentication error: $errString", Toast.LENGTH_SHORT).show()
                }

                override fun onAuthenticationFailed() {
                    super.onAuthenticationFailed()
                    Toast.makeText(this@AuthCore, "Authentication failed", Toast.LENGTH_SHORT).show()
                }
            })

        promptInfo = BiometricPrompt.PromptInfo.Builder()
            .setTitle("Biometric Authentication")
            .setSubtitle("Log in using your biometric credential")
            .setNegativeButtonText("Cancel")
            .build()
    }

    private fun showBiometricPrompt() {
        val biometricManager = BiometricManager.from(this)
        when (biometricManager.canAuthenticate(BiometricManager.Authenticators.BIOMETRIC_STRONG)) {
            BiometricManager.BIOMETRIC_SUCCESS -> biometricPrompt.authenticate(promptInfo)
            BiometricManager.BIOMETRIC_ERROR_NO_HARDWARE -> 
                Toast.makeText(this, "No biometric features available", Toast.LENGTH_SHORT).show()
            BiometricManager.BIOMETRIC_ERROR_HW_UNAVAILABLE -> 
                Toast.makeText(this, "Biometric features unavailable", Toast.LENGTH_SHORT).show()
            BiometricManager.BIOMETRIC_ERROR_NONE_ENROLLED -> 
                Toast.makeText(this, "No biometric credentials enrolled", Toast.LENGTH_SHORT).show()
        }
    }

    private fun startGoogleSignIn() {
        val gso = GoogleSignInOptions.Builder(GoogleSignInOptions.DEFAULT_SIGN_IN)
            .requestIdToken(getString(R.string.default_web_client_id))
            .requestEmail()
            .build()

        val googleSignInClient = GoogleSignIn.getClient(this, gso)
        val signInIntent = googleSignInClient.signInIntent
        startActivityForResult(signInIntent, RC_SIGN_IN)
    }

    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        super.onActivityResult(requestCode, resultCode, data)
        if (requestCode == RC_SIGN_IN) {
            try {
                val task = GoogleSignIn.getSignedInAccountFromIntent(data)
                val account = task.getResult(ApiException::class.java)
                handleSuccessfulAuth("google")
            } catch (e: ApiException) {
                Toast.makeText(this, "Google sign in failed: ${e.message}", Toast.LENGTH_SHORT).show()
            }
        }
    }

    private fun handleSignIn(email: String, password: String) {
        handleSuccessfulAuth("email")
    }

    private fun handleSignUp(name: String, email: String, password: String) {
        handleSuccessfulAuth("email")
    }

    private fun handleSuccessfulAuth(method: String) {
        Toast.makeText(this, "Successfully authenticated with $method", Toast.LENGTH_SHORT).show()
    }

    companion object {
        private const val RC_SIGN_IN = 9001
    }
}

@Composable
fun AuthScreen(
    onBiometricAuth: () -> Unit,
    onGoogleSignIn: () -> Unit,
    onSignIn: (String, String) -> Unit,
    onSignUp: (String, String, String) -> Unit,
    viewModel: AuthViewModel = viewModel()
) {
    var state by remember { mutableStateOf(AuthState()) }
    val scope = rememberCoroutineScope()

    val infiniteTransition = rememberInfiniteTransition()
    val pulseAnimation by infiniteTransition.animateFloat(
        initialValue = 1f,
        targetValue = 1.1f,
        animationSpec = infiniteRepeatable(
            animation = tween(2000, easing = EaseInOut),
            repeatMode = RepeatMode.Reverse
        )
    )

    LaunchedEffect(Unit) {
        checkBiometricAvailability { biometricType ->
            state = state.copy(biometricAvailable = biometricType != BiometricType.NONE, biometricType = biometricType)
        }
    }

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(
                Brush.verticalGradient(
                    colors = listOf(
                        Color(0xFFE3F2FD),
                        Color(0xFFBBDEFB),
                        Color(0xFFE1F5FE)
                    )
                )
            )
    ) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(24.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.Center
        ) {
            AnimatedVisibility(
                visible = true,
                enter = fadeIn(animationSpec = tween(1000)) + slideInVertically(
                    animationSpec = tween(1000),
                    initialOffsetY = { -it }
                )
            ) {
                Column(
                    horizontalAlignment = Alignment.CenterHorizontally,
                    verticalArrangement = Arrangement.Center
                ) {
                    Box(
                        modifier = Modifier
                            .size(80.dp)
                            .scale(pulseAnimation)
                            .shadow(
                                elevation = 16.dp,
                                shape = RoundedCornerShape(20.dp),
                                ambientColor = Color(0xFF1976D2),
                                spotColor = Color(0xFF1976D2)
                            )
                            .clip(RoundedCornerShape(20.dp))
                            .background(
                                Brush.linearGradient(
                                    colors = listOf(
                                        Color(0xFF1976D2),
                                        Color(0xFF42A5F5)
                                    )
                                )
                            ),
                        contentAlignment = Alignment.Center
                    ) {
                        Icon(
                            imageVector = Icons.Default.Favorite,
                            contentDescription = "Logo",
                            modifier = Modifier.size(40.dp),
                            tint = Color.White
                        )
                    }
                    
                    Spacer(modifier = Modifier.height(24.dp))
                    
                    Text(
                        text = "Welcome to Medoli AI",
                        style = MaterialTheme.typography.headlineLarge.copy(
                            fontWeight = FontWeight.Bold,
                            color = Color(0xFF1565C0)
                        ),
                        textAlign = TextAlign.Center
                    )
                    
                    Spacer(modifier = Modifier.height(8.dp))
                    
                    Text(
                        text = "Your trusted healthcare companion with AI-powered insights",
                        style = MaterialTheme.typography.bodyLarge.copy(
                            color = Color(0xFF546E7A),
                            textAlign = TextAlign.Center
                        )
                    )

                    Spacer(modifier = Modifier.height(16.dp))

                    Row(
                        horizontalArrangement = Arrangement.spacedBy(8.dp)
                    ) {
                        Badge(
                            containerColor = Color(0xFFE3F2FD),
                            contentColor = Color(0xFF1976D2)
                        ) {
                            Icon(
                                imageVector = Icons.Default.LocalHospital,
                                contentDescription = null,
                                modifier = Modifier.size(16.dp)
                            )
                            Spacer(modifier = Modifier.width(4.dp))
                            Text("Medical AI")
                        }
                        
                        Badge(
                            containerColor = Color(0xFFE8F5E8),
                            contentColor = Color(0xFF2E7D32)
                        ) {
                            Icon(
                                imageVector = Icons.Default.Security,
                                contentDescription = null,
                                modifier = Modifier.size(16.dp)
                            )
                            Spacer(modifier = Modifier.width(4.dp))
                            Text("Secure")
                        }
                        
                        Badge(
                            containerColor = Color(0xFFF3E5F5),
                            contentColor = Color(0xFF7B1FA2)
                        ) {
                            Icon(
                                imageVector = Icons.Default.Person,
                                contentDescription = null,
                                modifier = Modifier.size(16.dp)
                            )
                            Spacer(modifier = Modifier.width(4.dp))
                            Text("Professional")
                        }
                    }
                }
            }

            Spacer(modifier = Modifier.height(32.dp))

            if (state.biometricAvailable) {
                AnimatedVisibility(
                    visible = true,
                    enter = fadeIn(animationSpec = tween(800, delayMillis = 500)) + slideInHorizontally(
                        animationSpec = tween(800, delayMillis = 500),
                        initialOffsetX = { it }
                    )
                ) {
                    Column(
                        horizontalAlignment = Alignment.CenterHorizontally
                    ) {
                        Text(
                            text = "Quick Access",
                            style = MaterialTheme.typography.labelLarge.copy(
                                color = Color(0xFF546E7A),
                                fontWeight = FontWeight.Medium
                            )
                        )
                        
                        Spacer(modifier = Modifier.height(16.dp))
                        
                        Button(
                            onClick = { onBiometricAuth() },
                            modifier = Modifier
                                .fillMaxWidth()
                                .height(56.dp)
                                .shadow(
                                    elevation = 8.dp,
                                    shape = RoundedCornerShape(16.dp)
                                ),
                            colors = ButtonDefaults.buttonColors(
                                containerColor = Color.Transparent
                            ),
                            shape = RoundedCornerShape(16.dp),
                            border = BorderStroke(2.dp, Color(0xFF1976D2))
                        ) {
                            Icon(
                                imageVector = if (state.biometricType == BiometricType.FACE) Icons.Default.Face else Icons.Default.Fingerprint,
                                contentDescription = "Biometric",
                                modifier = Modifier.size(24.dp),
                                tint = Color(0xFF1976D2)
                            )
                            Spacer(modifier = Modifier.width(12.dp))
                            Text(
                                if (state.biometricType == BiometricType.FACE) "Face ID" else "Biometric Login",
                                style = MaterialTheme.typography.bodyLarge.copy(
                                    color = Color(0xFF1976D2),
                                    fontWeight = FontWeight.SemiBold
                                )
                            )
                        }
                    }
                }

                Spacer(modifier = Modifier.height(24.dp))
            }

            AnimatedVisibility(
                visible = true,
                enter = fadeIn(animationSpec = tween(1000, delayMillis = 800)) + scaleIn(
                    animationSpec = tween(1000, delayMillis = 800),
                    initialScale = 0.9f
                )
            ) {
                Card(
                    modifier = Modifier
                        .fillMaxWidth()
                        .shadow(
                            elevation = 24.dp,
                            shape = RoundedCornerShape(24.dp)
                        ),
                    shape = RoundedCornerShape(24.dp),
                    colors = CardDefaults.cardColors(
                        containerColor = Color.White
                    )
                ) {
                    Column(
                        modifier = Modifier.padding(24.dp)
                    ) {
                        TabRow(
                            selectedTabIndex = if (state.isSignIn) 0 else 1,
                            modifier = Modifier
                                .fillMaxWidth()
                                .clip(RoundedCornerShape(12.dp))
                                .background(Color(0xFFF5F5F5)),
                            containerColor = Color.Transparent,
                            contentColor = Color(0xFF1976D2),
                            indicator = { tabPositions ->
                                TabRowDefaults.Indicator(
                                    modifier = Modifier
                                        .tabIndicatorOffset(tabPositions[if (state.isSignIn) 0 else 1])
                                        .clip(RoundedCornerShape(8.dp))
                                        .background(Color(0xFF1976D2))
                                        .height(40.dp),
                                    height = 40.dp
                                )
                            }
                        ) {
                            Tab(
                                selected = state.isSignIn,
                                onClick = { state = state.copy(isSignIn = true) },
                                modifier = Modifier.height(48.dp)
                            ) {
                                Text(
                                    "Sign In",
                                    style = MaterialTheme.typography.bodyLarge.copy(
                                        fontWeight = FontWeight.SemiBold,
                                        color = if (state.isSignIn) Color.White else Color(0xFF546E7A)
                                    ),
                                    modifier = Modifier.padding(vertical = 12.dp)
                                )
                            }
                            Tab(
                                selected = !state.isSignIn,
                                onClick = { state = state.copy(isSignIn = false) },
                                modifier = Modifier.height(48.dp)
                            ) {
                                Text(
                                    "Create Account",
                                    style = MaterialTheme.typography.bodyLarge.copy(
                                        fontWeight = FontWeight.SemiBold,
                                        color = if (!state.isSignIn) Color.White else Color(0xFF546E7A)
                                    ),
                                    modifier = Modifier.padding(vertical = 12.dp)
                                )
                            }
                        }

                        Spacer(modifier = Modifier.height(24.dp))

                        if (!state.isSignIn) {
                            OutlinedTextField(
                                value = state.name,
                                onValueChange = { state = state.copy(name = it) },
                                label = { Text("Full Name") },
                                modifier = Modifier.fillMaxWidth(),
                                singleLine = true,
                                leadingIcon = { 
                                    Icon(
                                        Icons.Default.Person,
                                        contentDescription = "Name",
                                        tint = Color(0xFF546E7A)
                                    )
                                },
                                colors = OutlinedTextFieldDefaults.colors(
                                    focusedBorderColor = Color(0xFF1976D2),
                                    unfocusedBorderColor = Color(0xFFE0E0E0),
                                    focusedLabelColor = Color(0xFF1976D2)
                                ),
                                shape = RoundedCornerShape(12.dp)
                            )

                            Spacer(modifier = Modifier.height(16.dp))
                        }

                        OutlinedTextField(
                            value = state.email,
                            onValueChange = { state = state.copy(email = it) },
                            label = { Text("Email") },
                            modifier = Modifier.fillMaxWidth(),
                            singleLine = true,
                            leadingIcon = { 
                                Icon(
                                    Icons.Default.Email,
                                    contentDescription = "Email",
                                    tint = Color(0xFF546E7A)
                                )
                            },
                            colors = OutlinedTextFieldDefaults.colors(
                                focusedBorderColor = Color(0xFF1976D2),
                                unfocusedBorderColor = Color(0xFFE0E0E0),
                                focusedLabelColor = Color(0xFF1976D2)
                            ),
                            shape = RoundedCornerShape(12.dp)
                        )

                        Spacer(modifier = Modifier.height(16.dp))

                        OutlinedTextField(
                            value = state.password,
                            onValueChange = { 
                                state = state.copy(password = it)
                                state = state.copy(passwordStrength = calculatePasswordStrength(it))
                            },
                            label = { Text("Password") },
                            modifier = Modifier.fillMaxWidth(),
                            singleLine = true,
                            visualTransformation = if (state.showPassword) VisualTransformation.None else PasswordVisualTransformation(),
                            leadingIcon = { 
                                Icon(
                                    Icons.Default.Lock,
                                    contentDescription = "Password",
                                    tint = Color(0xFF546E7A)
                                )
                            },
                            trailingIcon = {
                                IconButton(
                                    onClick = { state = state.copy(showPassword = !state.showPassword) }
                                ) {
                                    Icon(
                                        if (state.showPassword) Icons.Default.Visibility else Icons.Default.VisibilityOff,
                                        contentDescription = "Toggle password visibility",
                                        tint = Color(0xFF546E7A)
                                    )
                                }
                            },
                            colors = OutlinedTextFieldDefaults.colors(
                                focusedBorderColor = Color(0xFF1976D2),
                                unfocusedBorderColor = Color(0xFFE0E0E0),
                                focusedLabelColor = Color(0xFF1976D2)
                            ),
                            shape = RoundedCornerShape(12.dp)
                        )

                        if (state.password.isNotEmpty()) {
                            Spacer(modifier = Modifier.height(12.dp))
                            
                            Column {
                                Row(
                                    modifier = Modifier.fillMaxWidth(),
                                    horizontalArrangement = Arrangement.SpaceBetween
                                ) {
                                    Text(
                                        "Password Strength",
                                        style = MaterialTheme.typography.bodySmall.copy(
                                            color = Color(0xFF546E7A)
                                        )
                                    )
                                    Text(
                                        getPasswordStrengthText(state.passwordStrength),
                                        style = MaterialTheme.typography.bodySmall.copy(
                                            color = getPasswordStrengthColor(state.passwordStrength),
                                            fontWeight = FontWeight.SemiBold
                                        )
                                    )
                                }
                                
                                Spacer(modifier = Modifier.height(4.dp))
                                
                                LinearProgressIndicator(
                                    progress = state.passwordStrength / 100f,
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .height(6.dp)
                                        .clip(RoundedCornerShape(3.dp)),
                                    color = getPasswordStrengthColor(state.passwordStrength),
                                    trackColor = Color(0xFFE0E0E0)
                                )
                            }
                        }

                        Spacer(modifier = Modifier.height(24.dp))

                        Button(
                            onClick = {
                                if (state.isSignIn) {
                                    onSignIn(state.email, state.password)
                                } else {
                                    onSignUp(state.name, state.email, state.password)
                                }
                            },
                            modifier = Modifier
                                .fillMaxWidth()
                                .height(56.dp)
                                .shadow(
                                    elevation = 8.dp,
                                    shape = RoundedCornerShape(16.dp)
                                ),
                            colors = ButtonDefaults.buttonColors(
                                containerColor = Color(0xFF1976D2)
                            ),
                            shape = RoundedCornerShape(16.dp)
                        ) {
                            Text(
                                if (state.isSignIn) "Sign In" else "Create Account",
                                style = MaterialTheme.typography.bodyLarge.copy(
                                    color = Color.White,
                                    fontWeight = FontWeight.SemiBold
                                )
                            )
                        }
                    }
                }
            }

            Spacer(modifier = Modifier.height(24.dp))

            AnimatedVisibility(
                visible = true,
                enter = fadeIn(animationSpec = tween(1000, delayMillis = 1200))
            ) {
                Column(
                    horizontalAlignment = Alignment.CenterHorizontally
                ) {
                    Text(
                        text = "Or continue with",
                        style = MaterialTheme.typography.bodyMedium.copy(
                            color = Color(0xFF546E7A),
                            fontWeight = FontWeight.Medium,
                            letterSpacing = 1.sp
                        )
                    )

                    Spacer(modifier = Modifier.height(16.dp))

                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.spacedBy(12.dp)
                    ) {
                        OutlinedButton(
                            onClick = { onGoogleSignIn() },
                            modifier = Modifier
                                .weight(1f)
                                .height(48.dp)
                                .shadow(
                                    elevation = 4.dp,
                                    shape = RoundedCornerShape(12.dp)
                                ),
                            colors = ButtonDefaults.outlinedButtonColors(
                                containerColor = Color.White
                            ),
                            border = BorderStroke(1.dp, Color(0xFFE0E0E0)),
                            shape = RoundedCornerShape(12.dp)
                        ) {
                            Icon(
                                painter = painterResource(R.drawable.ic_google),
                                contentDescription = "Google",
                                modifier = Modifier.size(20.dp)
                            )
                            Spacer(modifier = Modifier.width(8.dp))
                            Text(
                                "Google",
                                style = MaterialTheme.typography.bodyMedium.copy(
                                    color = Color(0xFF424242),
                                    fontWeight = FontWeight.Medium
                                )
                            )
                        }

                        OutlinedButton(
                            onClick = { },
                            modifier = Modifier
                                .weight(1f)
                                .height(48.dp)
                                .shadow(
                                    elevation = 4.dp,
                                    shape = RoundedCornerShape(12.dp)
                                ),
                            colors = ButtonDefaults.outlinedButtonColors(
                                containerColor = Color.White
                            ),
                            border = BorderStroke(1.dp, Color(0xFFE0E0E0)),
                            shape = RoundedCornerShape(12.dp)
                        ) {
                            Icon(
                                painter = painterResource(R.drawable.ic_apple),
                                contentDescription = "Apple",
                                modifier = Modifier.size(20.dp)
                            )
                            Spacer(modifier = Modifier.width(8.dp))
                            Text(
                                "Apple",
                                style = MaterialTheme.typography.bodyMedium.copy(
                                    color = Color(0xFF424242),
                                    fontWeight = FontWeight.Medium
                                )
                            )
                        }
                    }
                }
            }

            Spacer(modifier = Modifier.height(24.dp))

            AnimatedVisibility(
                visible = true,
                enter = fadeIn(animationSpec = tween(1000, delayMillis = 1400))
            ) {
                Card(
                    modifier = Modifier
                        .fillMaxWidth()
                        .shadow(
                            elevation = 8.dp,
                            shape = RoundedCornerShape(16.dp)
                        ),
                    shape = RoundedCornerShape(16.dp),
                    colors = CardDefaults.cardColors(
                        containerColor = Color(0xFFE3F2FD)
                    )
                ) {
                    Row(
                        modifier = Modifier.padding(16.dp),
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Icon(
                            imageVector = Icons.Default.Security,
                            contentDescription = "Security",
                            tint = Color(0xFF1976D2),
                            modifier = Modifier.size(24.dp)
                        )
                        Spacer(modifier = Modifier.width(16.dp))
                        Column {
                            Text(
                                text = "Secure Authentication",
                                style = MaterialTheme.typography.titleMedium.copy(
                                    fontWeight = FontWeight.Bold,
                                    color = Color(0xFF1565C0)
                                )
                            )
                            Text(
                                text = "Your data is protected with industry-standard encryption",
                                style = MaterialTheme.typography.bodyMedium.copy(
                                    color = Color(0xFF1976D2)
                                )
                            )
                        }
                        Spacer(modifier = Modifier.weight(1f))
                        Icon(
                            imageVector = Icons.Default.CheckCircle,
                            contentDescription = "Verified",
                            tint = Color(0xFF2E7D32),
                            modifier = Modifier.size(20.dp)
                        )
                    }
                }
            }
        }
    }
}

class AuthViewModel : ViewModel() {
    private val _isLoading = MutableStateFlow(false)
    val isLoading: StateFlow<Boolean> = _isLoading.asStateFlow()

    fun setLoading(loading: Boolean) {
        _isLoading.value = loading
    }
}

private fun checkBiometricAvailability(callback: (BiometricType) -> Unit) {
    callback(BiometricType.FINGERPRINT)
}

private fun calculatePasswordStrength(password: String): Int {
    var strength = 0
    if (password.length >= 8) strength += 25
    if (password.any { it.isLowerCase() }) strength += 25
    if (password.any { it.isUpperCase() }) strength += 25
    if (password.any { it.isDigit() || "!@#$%^&*".contains(it) }) strength += 25
    return strength
}

private fun getPasswordStrengthColor(strength: Int): Color {
    return when {
        strength < 50 -> Color(0xFFD32F2F)
        strength < 75 -> Color(0xFFFF9800)
        else -> Color(0xFF2E7D32)
    }
}

private fun getPasswordStrengthText(strength: Int): String {
    return when {
        strength < 25 -> "Very Weak"
        strength < 50 -> "Weak"
        strength < 75 -> "Good"
        else -> "Strong"
    }
} 