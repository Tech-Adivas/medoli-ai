// medora-monorepo/build.gradle.kts
// This file applies common plugins and repositories to all subprojects.

plugins {
    // Declare all Kotlin plugins used *anywhere* in the project with 'apply false'.
    // Their versions are resolved via libraries.versions.toml.
    // This is crucial to avoid the "Kotlin Gradle plugin loaded multiple times" error.
    alias(libs.plugins.kotlin.jvm) apply false
    alias(libs.plugins.kotlin.multiplatform) apply false
    alias(libs.plugins.kotlin.plugin.serialization) apply false
    alias(libs.plugins.kotlin.plugin.spring) apply false
    alias(libs.plugins.kotlin.plugin.jpa) apply false
    alias(libs.plugins.kotlin.android) apply false // For `kotlin-android` plugin (used in Android app modules)

    // Android Gradle Plugin itself is declared in settings.gradle.kts pluginManagement
    alias(libs.plugins.android.application) apply false
    alias(libs.plugins.android.library) apply false

    // Spring Boot and Dependency Management plugins (also applied with apply false)
    alias(libs.plugins.spring.boot) apply false
    alias(libs.plugins.spring.dependency.management) apply false
}

// Define common repositories for all subprojects
allprojects {
    repositories {
        google()
        mavenCentral()
        gradlePluginPortal()
        maven("https://maven.pkg.jetbrains.space/public/p/compose/dev") // For Compose Multiplatform (if used)
    }
}

// Optionally, define global tasks here
tasks.register("cleanAll") {
    group = "build"
    description = "Cleans all build directories in the monorepo"
    delete(rootProject.buildDir)
}