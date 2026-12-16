package com.mordeviel.mordeviel

import io.flutter.embedding.android.FlutterActivity
import io.flutter.embedding.engine.FlutterEngine
import io.flutter.plugin.common.MethodChannel
import android.content.Intent
import android.os.Build
import android.app.Notification
import android.app.NotificationManager
import androidx.credentials.CredentialManager
import androidx.credentials.CredentialManagerCallback
import androidx.credentials.GetCredentialRequest
import androidx.credentials.GetCredentialResponse
import androidx.credentials.exceptions.GetCredentialCancellationException
import androidx.credentials.exceptions.GetCredentialException
import androidx.core.content.ContextCompat
import com.google.android.libraries.identity.googleid.GetSignInWithGoogleOption
import com.google.android.libraries.identity.googleid.GoogleIdTokenCredential

class MainActivity : FlutterActivity() {
    private var messageChannel: MethodChannel? = null
    private val mereGrandUnityActivity = "com.unity3d.player.UnityPlayerGameActivity"
    override fun onResume() {
        super.onResume()
        MessageNotificationService.foreground = true
    }
    override fun onPause() {
        MessageNotificationService.foreground = false
        super.onPause()
    }
    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        setIntent(intent)
        intent.getStringExtra("social_payload")?.let { payload ->
            messageChannel?.invokeMethod("notification", payload)
            intent.removeExtra("social_payload")
        }
    }
    override fun configureFlutterEngine(flutterEngine: FlutterEngine) {
        super.configureFlutterEngine(flutterEngine)
        MethodChannel(flutterEngine.dartExecutor.binaryMessenger, "mordeviel/google")
            .setMethodCallHandler { call, result ->
                if (call.method != "signIn") {
                    result.notImplemented()
                    return@setMethodCallHandler
                }
                try {
                    val option = GetSignInWithGoogleOption.Builder(call.arguments as String).build()
                    val request = GetCredentialRequest.Builder().addCredentialOption(option).build()
                    CredentialManager.create(this).getCredentialAsync(
                        this, request, null, ContextCompat.getMainExecutor(this),
                        object : CredentialManagerCallback<GetCredentialResponse, GetCredentialException> {
                            override fun onResult(response: GetCredentialResponse) {
                                val token = runCatching {
                                    GoogleIdTokenCredential.createFrom(response.credential.data).idToken
                                }.getOrNull()
                                if (token == null) result.error("invalid", null, null)
                                else result.success(token)
                            }
                            override fun onError(e: GetCredentialException) {
                                if (e is GetCredentialCancellationException) result.success(null)
                                else result.error("google", null, null)
                            }
                        }
                    )
                } catch (_: Exception) {
                    result.error("google", null, null)
                }
            }
        MethodChannel(flutterEngine.dartExecutor.binaryMessenger, "mordeviel/updates")
            .setMethodCallHandler { call, result ->
                try {
                    val allowed = Build.VERSION.SDK_INT < 26 || packageManager.canRequestPackageInstalls()
                    when (call.method) {
                        "settings" -> {
                            if (!allowed) startActivity(Intent(
                                android.provider.Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES,
                                android.net.Uri.parse("package:$packageName")
                            ))
                            result.success(null)
                        }
                        "install" -> {
                            val file = java.io.File(cacheDir, "updates/mordeviel.apk")
                            val apk = packageManager.getPackageArchiveInfo(file.path, 0)
                            val expected = call.argument<String>("version")!!.split('+')
                            val current = packageManager.getPackageInfo(packageName, 0)
                            fun code(info: android.content.pm.PackageInfo) =
                                androidx.core.content.pm.PackageInfoCompat.getLongVersionCode(info)
                            when {
                                apk == null || apk.packageName != packageName ->
                                    result.error("invalid", null, null)
                                apk.versionName != expected.first() || code(apk) < code(current) ||
                                    (expected.size > 1 && expected[1].toLong() != code(apk)) ->
                                    result.error("version", null, null)
                                !allowed -> result.success(false)
                                else -> {
                                    val uri = androidx.core.content.FileProvider.getUriForFile(
                                        this, "$packageName.updates", file)
                                    startActivity(Intent(Intent.ACTION_VIEW)
                                        .setDataAndType(uri, "application/vnd.android.package-archive")
                                        .addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION))
                                    result.success(true)
                                }
                            }
                        }
                        else -> result.notImplemented()
                    }
                } catch (_: Exception) {
                    result.error("installer", null, null)
                }
            }
        MethodChannel(flutterEngine.dartExecutor.binaryMessenger, "mordeviel/mere_grand")
            .setMethodCallHandler { call, result ->
                if (call.method != "launch") {
                    result.notImplemented()
                    return@setMethodCallHandler
                }
                try {
                    val session = call.argument<String>("session") ?: ""
                    // UnityPlayerGameActivity is supplied by the embedded unityLibrary
                    // module and runs inside this same Mordeviel package/process.
                    val launch = Intent().setClassName(packageName, mereGrandUnityActivity)
                        .putExtra("mordeviel.meregrand.session", session)
                    startActivity(launch)
                    result.success(true)
                } catch (_: android.content.ActivityNotFoundException) {
                    // Until Unity is embedded as a Gradle library, never fall back to
                    // launching a separately installed application.
                    result.success(false)
                } catch (_: Exception) {
                    result.error("meregrand_unity_unavailable", "Le moteur intégré est indisponible.", null)
                }
            }
        messageChannel = MethodChannel(flutterEngine.dartExecutor.binaryMessenger, "mordeviel/private_messages")
        messageChannel?.setMethodCallHandler { call, result ->
            try {
                when (call.method) {
                    "start" -> {
                        val intent = Intent(this, MessageNotificationService::class.java)
                            .putExtra("base", call.argument<String>("base"))
                            .putExtra("token", call.argument<String>("token"))
                            .putExtra("phoneSound", call.argument<Boolean>("phoneSound") ?: false)
                        if (Build.VERSION.SDK_INT >= 26) startForegroundService(intent) else startService(intent)
                        result.success(true)
                    }
                    "stop" -> {
                        stopService(Intent(this, MessageNotificationService::class.java))
                        if (Build.VERSION.SDK_INT >= 23) {
                            val manager = getSystemService(NotificationManager::class.java)
                            for (notice in manager.activeNotifications) {
                                val message = if (Build.VERSION.SDK_INT >= 26)
                                    notice.notification.channelId in listOf(MessageNotificationService.CAVE, MessageNotificationService.PHONE)
                                    else notice.notification.category == Notification.CATEGORY_MESSAGE
                                if (message) manager.cancel(notice.id)
                            }
                        }
                        result.success(true)
                    }
                    "running" -> result.success(MessageNotificationService.running)
                    "takePayload" -> {
                        result.success(intent.getStringExtra("social_payload"))
                        intent.removeExtra("social_payload")
                    }
                    else -> result.notImplemented()
                }
            } catch (_: Exception) { result.error("messages_unavailable", "Réception des messages indisponible.", null) }
        }
        MethodChannel(flutterEngine.dartExecutor.binaryMessenger, "mordeviel/game_session")
            .setMethodCallHandler { call, result ->
                try {
                    when (call.method) {
                        "start" -> {
                            val intent = Intent(this, GameSessionService::class.java)
                                .putExtra("code", call.argument<String>("code") ?: "")
                            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                                startForegroundService(intent)
                            } else {
                                startService(intent)
                            }
                            result.success(true)
                        }
                        "stop" -> {
                            stopService(Intent(this, GameSessionService::class.java))
                            result.success(true)
                        }
                        else -> result.notImplemented()
                    }
                } catch (error: Exception) {
                    result.error("game_session_unavailable", "Connexion en arrière-plan indisponible.", null)
                }
            }
    }
}
