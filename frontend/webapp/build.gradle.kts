// medora-monorepo/frontend/webApp/build.gradle.kts
// Your Kotlin/JS web application module.

plugins {
    kotlin("multiplatform") // Updated from kotlin("js") to kotlin("multiplatform")
}

kotlin {
    js(IR) {
        browser()
        binaries.executable()
    }
    
    sourceSets {
        val jsMain by getting {
            dependencies {
                implementation(project(":frontend:shared")) // Dependency on the shared KMP module
            }
        }
        
        val jsTest by getting {
            dependencies {
                implementation(kotlin("test"))
            }
        }
    }
}