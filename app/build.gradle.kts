plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "com.minutemind.trivia"
    compileSdk = 36

    defaultConfig {
        applicationId = "com.minutemind.trivia"
        minSdk = 26
        targetSdk = 36
        versionCode = 4
        versionName = "0.3.1-testads"
    }

    buildFeatures { buildConfig = true }
    // Test ads are mandatory for debug; live ads additionally require a deliberate
    // release build opt-in after account approval and privacy checks.
    val liveAdsRequested = providers.gradleProperty("admobLiveAds").orNull == "true"
    buildTypes {
        getByName("debug") {
            // Separate install so the existing working prototype and saved scores stay untouched.
            applicationIdSuffix = ".adtest"
            buildConfigField("boolean", "LIVE_ADS", "false")
        }
        getByName("release") {
            isMinifyEnabled = false
            buildConfigField("boolean", "LIVE_ADS", if (liveAdsRequested) "true" else "false")
        }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = "17" }
}


dependencies {
    implementation("com.google.android.gms:play-services-ads:25.5.0")
    implementation("com.google.android.ump:user-messaging-platform:4.0.0")
}
