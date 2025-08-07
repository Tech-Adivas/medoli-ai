// medora-monorepo/common-dtos/build.gradle.kts.kts
// This module provides shared Data Transfer Objects across backend and frontend.

plugins {
	kotlin("multiplatform") // Apply Kotlin Multiplatform plugin
	kotlin("plugin.serialization") // Apply Serialization plugin for kotlinx.serialization
	alias(libs.plugins.android.library) // <--- ADD THIS LINE HERE for the Android target
}

kotlin {
	// Define targets for all platforms that will consume these DTOs
	jvm() // For Spring Boot backend
	androidTarget {
		compilations.all {
			kotlinOptions.jvmTarget = "17" // Android typically uses 1.8 for bytecode
		}
	}
	iosX64() // For iOS simulator on Intel Macs
	iosArm64() // For iOS devices
	iosSimulatorArm64() // For iOS simulator on Apple Silicon Macs
	js(IR) { browser() } // For Kotlin/JS web frontend

	sourceSets {
		val commonMain by getting {
			dependencies {
				// kotlinx.serialization-json is needed for @Serializable annotation
				implementation(libs.kotlinx.serialization.json)
			}
		}
		// No platform-specific implementations are usually needed for pure DTOs
		// You can leave androidMain, iosMain, jsMain source sets empty if no platform-specific logic is needed for DTOs.
	}
}

// Ensure the module is treated as a Java library when compiled for JVM
// This helps with compatibility and toolchains.
java {
	toolchain {
		languageVersion.set(JavaLanguageVersion.of(17)) // Use Java 21 for JVM compilation
	}
}

// --- ADD THIS ANDROID CONFIGURATION BLOCK HERE ---
android {
	// Namespace is mandatory for Android Gradle Plugin 7.0+
	namespace = "com.medora.common.dtos" // Choose an appropriate namespace for your DTOs

	// Use the compileSdk version defined in your libs.versions.toml
	compileSdk = libs.versions.androidCompileSdk.get().toInt()

	defaultConfig {
		// Use the minSdk version defined in your libs.versions.toml
		minSdk = libs.versions.androidMinSdk.get().toInt()
	}

	// You might also need to add sourceSets or other common Android configurations if applicable for a library.
	// For DTOs, usually the namespace, compileSdk, and minSdk are sufficient.
}