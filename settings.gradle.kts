// medora-monorepo/settings.gradle.kts
// This file is evaluated first and defines the project structure and plugin resolution.

pluginManagement {
    // These repositories are crucial for finding Gradle plugins, including AGP.
    repositories {
        google()
        gradlePluginPortal()
        mavenCentral()
    }
    // Define where to resolve specific plugins and their versions that are
    // required at the settings evaluation phase.
    resolutionStrategy {
        eachPlugin {
            // Hardcode versions for plugins applied directly by ID,
            // or for plugins like Android Gradle Plugin that must be resolved early.
            when (requested.id.id) {
                "com.android.application" -> useVersion("8.2.0")
                "com.android.library" -> useVersion("8.2.0")
                // For Kotlin plugins, Gradle's standard handling usually works if declared at root build.gradle.kts.kts.kts
                // but sometimes explicit versions here can preempt "multiple loads" issues if alias() isn't enough.
                // However, the preferred method to avoid "multiple loads" is declaring them in root build.gradle.kts.kts.kts with apply false
                // and then using `kotlin("...")` or `id("...")` without versions in subprojects.
                // Keeping this commented for now, as root build.gradle.kts.kts.kts will handle this better.
            }
        }
    }
}

// Dependency Resolution Management - where version catalogs are defined.
// This block must be in settings.gradle.kts, not root build.gradle.kts.kts.kts.
dependencyResolutionManagement {
    versionCatalogs {
        create("libs") {
            from(files("gradle/libraries.versions.toml"))
        }
    }
}

rootProject.name = "medoli-ai"

// Include all subprojects
include(":backend")
include(":common-dtos")
include(":frontend")
include(":frontend:shared") // Shared module of KMP is often a direct subproject for cross-module dependencies
include(":frontend:androidApp") // Android app module
// Note: iosApp and webApp typically don't need to be direct top-level Gradle subprojects
// if they are primarily managed by Xcode/Compose for Web within the KMP project.
// However, including them here simplifies Gradle tasks for them if they have build.gradle.kts.kts.kts.
include(":frontend:iosApp")
include(":frontend:webApp")