// medora-monorepo/frontend/build.gradle.kts
// This file acts as the root of your Kotlin Multiplatform project.
// It declares plugins for its sub-modules to use.

plugins {
    // These plugins are declared here with `apply false` so that
    // the sub-modules (androidApp, shared) can easily pick them up
    // using `kotlin("...")` or `alias(libs.plugins.android.application)` etc.
    alias(libs.plugins.kotlin.multiplatform) apply false
    alias(libs.plugins.android.application) apply false
    alias(libs.plugins.android.library) apply false
    alias(libs.plugins.kotlin.plugin.serialization) apply false
    alias(libs.plugins.kotlin.android) apply false // Ensure this is also present
}

// You might put common repositories here if they differ from the root.
// allprojects {
//    repositories {
//        maven("https://maven.pkg.jetbrains.space/public/p/compose/dev")
//    }
// }

// No direct 'android {}' block here, as this is just a parent module.
// Android configurations for compileSdk/minSdk are managed in the actual Android subprojects (androidApp, shared).