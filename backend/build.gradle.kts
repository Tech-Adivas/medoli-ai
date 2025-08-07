// medora-monorepo/backend/build.gradle.kts
// Spring Boot Backend application module.

plugins {
	id("org.springframework.boot") // Spring Boot plugin
	id("io.spring.dependency-management") // Spring Dependency Management plugin
	kotlin("jvm") // Kotlin JVM plugin
	kotlin("plugin.spring") // Kotlin Spring compiler plugin
	kotlin("plugin.jpa") // Kotlin JPA compiler plugin (for data classes to be open)
	kotlin("kapt") // Kotlin annotation processing tool (for JPA, etc.)
}

group = "com.medora"
version = "0.0.1-SNAPSHOT"

// Set Java toolchain for this module explicitly to Java 17
java {
	toolchain {
		languageVersion.set(JavaLanguageVersion.of(17))
	}
}

dependencies {
	implementation(libs.spring.boot.starter.web)
	implementation(libs.spring.boot.starter.data.jpa)
	implementation(libs.spring.boot.starter.security)
	implementation(libs.spring.boot.starter.validation)
	implementation(libs.jackson.module.kotlin)
	implementation(libs.kotlin.reflect) // Needed for Spring Boot's Kotlin support
	implementation(libs.kotlin.stdlib.jdk8) // Still useful for some stdlib features

	// Kotlin Coroutines for suspend functions
	implementation("org.jetbrains.kotlinx:kotlinx-coroutines-core:1.7.3")
	implementation("org.jetbrains.kotlinx:kotlinx-coroutines-reactor:1.7.3")

	// Medical AI and ML features
	implementation(libs.spring.boot.starter.websocket) // For real-time telemedicine
	implementation(libs.spring.boot.starter.actuator) // For health monitoring
	implementation(libs.spring.boot.starter.cache) // For caching medical data
	implementation(libs.spring.boot.starter.data.redis) // For session management and caching
	implementation(libs.spring.boot.starter.webflux) // For file upload processing
	implementation(libs.spring.boot.starter.mail) // For email notifications

	// File processing and compression
	implementation(libs.zip4j)
	implementation(libs.apache.commons.compress)

	// PDF generation for medical reports
	implementation(libs.itext7.core)

	// Excel processing for data export
	implementation(libs.apache.poi)
	implementation(libs.apache.poi.ooxml)

	runtimeOnly(libs.postgresql) // PostgreSQL JDBC driver

	// JWT (JJWT)
	implementation(libs.jjwt.api)
	runtimeOnly(libs.jjwt.impl)
	runtimeOnly(libs.jjwt.jackson)

	developmentOnly(libs.spring.boot.devtools) // DevTools for hot-reloading

	// Dependency on the common-dtos module
	// Gradle will automatically pick the JVM variant of common-dtos
	implementation(project(":common-dtos"))

	// Test dependencies
	testImplementation(libs.spring.boot.starter.test)
	testImplementation(libs.spring.security.test) // For testing Spring Security
}

// Configure Kotlin compilation options
tasks.withType<org.jetbrains.kotlin.gradle.tasks.KotlinCompile> {
	kotlinOptions {
		freeCompilerArgs += "-Xjsr305=strict" // Recommended for Spring Boot with Kotlin
		jvmTarget = "17" // Ensure JVM target matches the toolchain
	}
}

// Configure Test tasks to use JUnit Platform (for JUnit 5)
tasks.withType<Test> {
	useJUnitPlatform()
}

// Spring Boot specific task configuration
tasks.jar {
	enabled = false // Disable default JAR task to use bootJar
}

tasks.bootJar {
	archiveFileName.set("medora-backend.jar")
}