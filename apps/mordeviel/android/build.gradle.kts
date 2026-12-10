allprojects {
    repositories {
        google()
        mavenCentral()
    }
}

val mordevielAndroidBuildPath = System.getenv("MORDEVIEL_ANDROID_BUILD_DIR")
    ?: "D:/Mordeviel_Unity/Mordeviel/Builds/Android/FlutterBuild"
val newBuildDir: Directory = rootProject.layout.dir(
    rootProject.providers.provider { rootProject.file(mordevielAndroidBuildPath) }
).get()
rootProject.layout.buildDirectory.value(newBuildDir)

subprojects {
    val newSubprojectBuildDir: Directory = newBuildDir.dir(project.name)
    project.layout.buildDirectory.value(newSubprojectBuildDir)
}
subprojects {
    project.evaluationDependsOn(":app")
}

tasks.register<Delete>("clean") {
    delete(rootProject.layout.buildDirectory)
}
