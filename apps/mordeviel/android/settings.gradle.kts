pluginManagement {
    val flutterSdkPath =
        run {
            val properties = java.util.Properties()
            file("local.properties").inputStream().use { properties.load(it) }
            val flutterSdkPath = properties.getProperty("flutter.sdk")
            require(flutterSdkPath != null) { "flutter.sdk not set in local.properties" }
            flutterSdkPath
        }

    includeBuild("$flutterSdkPath/packages/flutter_tools/gradle")

    repositories {
        google()
        mavenCentral()
        gradlePluginPortal()
    }
}

plugins {
    id("dev.flutter.flutter-plugin-loader") version "1.0.0"
    id("com.android.application") version "9.1.1" apply false
    id("com.android.library") version "9.1.1" apply false
    id("org.jetbrains.kotlin.android") version "2.3.20" apply false
}

include(":app")

// Unity is exported as a Library on D: before the combined Mordeviel APK is built.
// Keeping the path outside Git avoids copying Unity's multi-gigabyte build output into the repo.
val mereGrandExportPointer = java.io.File(
    "D:/Mordeviel_Unity/SoireeDeMereGrand/Builds/Android/UnityAsLibrary/current.txt"
)
// Base APK profile excludes Unity; the regular combined profile keeps the prior behavior.
val includeMereGrandUnity = System.getenv("MEREGRAND_INCLUDE_UNITY") != "0"
if (includeMereGrandUnity && mereGrandExportPointer.isFile) {
    val exportRoot = java.io.File(mereGrandExportPointer.readText().trim())
    val unityLibrary = java.io.File(exportRoot, "unityLibrary")
    require(unityLibrary.isDirectory) {
        "Export Unity as a Library invalide : ${unityLibrary.absolutePath}"
    }
    include(":unityLibrary")
    project(":unityLibrary").projectDir = unityLibrary
}
