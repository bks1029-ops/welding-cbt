import java.io.FileInputStream
import java.util.Properties

plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

// 릴리스 서명 키 — keystore.properties 는 .gitignore 로 저장소에 올리지 않는다.
val keystorePropsFile = rootProject.file("keystore.properties")
val keystoreProps = Properties().apply {
    if (keystorePropsFile.exists()) FileInputStream(keystorePropsFile).use { load(it) }
}
val hasReleaseKeystore = keystorePropsFile.exists() &&
    !(keystoreProps.getProperty("storeFile") ?: "").isBlank()

android {
    namespace = "com.bks892.weldingcbt"
    compileSdk = 36

    defaultConfig {
        applicationId = "com.bks892.weldingcbt"
        minSdk = 24
        targetSdk = 36
        versionCode = 9
        versionName = "1.0.8"
    }

    signingConfigs {
        if (hasReleaseKeystore) {
            create("release") {
                storeFile = rootProject.file(keystoreProps.getProperty("storeFile"))
                storePassword = keystoreProps.getProperty("storePassword")
                keyAlias = keystoreProps.getProperty("keyAlias")
                keyPassword = keystoreProps.getProperty("keyPassword")
                storeType = keystoreProps.getProperty("storeType") ?: "PKCS12"
            }
        }
    }

    buildTypes {
        release {
            isMinifyEnabled = false          // WebView 브리지(@JavascriptInterface) 보존이 우선
            if (hasReleaseKeystore) signingConfig = signingConfigs.getByName("release")
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions {
        jvmTarget = "17"
    }
    buildFeatures {
        buildConfig = true
    }

    // data.js(2MB)는 이미 base64 그림이 들어 있어 다시 압축해 봐야 줄지 않는다.
    androidResources {
        noCompress += listOf("html", "js", "css", "svg", "json", "webmanifest")
    }
}

// ── 웹앱을 앱 assets 으로 동기화 ──────────────────────────────────────────
// projects/welding-cbt 의 실행 파일만 골라 app/src/main/assets/www 로 복사한다.
// 빌드할 때마다 자동 실행되므로 웹앱을 고치고 빌드만 하면 앱에도 반영된다.
val webRootDir = rootProject.file("..")
val syncWebAssets = tasks.register<Sync>("syncWebAssets") {
    from(webRootDir) {
        include("index.html", "data.js", "study.js", "materials.js", "explanations.js", "favicon.svg", "manifest.webmanifest")
        include("assets/materials/**")
        include("assets/explain/**")
        include("icon-180.png", "icon-192.png", "icon-512.png")
        exclude("**/*.map", "**/.DS_Store")
    }
    into(layout.projectDirectory.dir("src/main/assets/www"))
}

tasks.named("preBuild") { dependsOn(syncWebAssets) }

dependencies {
    implementation("androidx.core:core-ktx:1.13.1")
    implementation("androidx.appcompat:appcompat:1.7.0")
    // 로컬 웹앱을 https://appassets.androidplatform.net 으로 안전하게 띄우는 WebViewAssetLoader
    implementation("androidx.webkit:webkit:1.11.0")
}
