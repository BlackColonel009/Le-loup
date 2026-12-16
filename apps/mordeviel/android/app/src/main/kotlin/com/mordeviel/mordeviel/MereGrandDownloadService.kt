package com.mordeviel.mordeviel

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.Context
import android.content.Intent
import android.content.pm.ServiceInfo
import android.os.Build
import android.os.IBinder
import android.os.PowerManager
import android.os.SystemClock
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.io.FileOutputStream
import java.net.HttpURLConnection
import java.net.URL
import java.security.MessageDigest
import java.util.Locale
import java.util.concurrent.ExecutorService
import java.util.concurrent.Executors
import java.util.concurrent.Future
import java.util.concurrent.atomic.AtomicBoolean

/** Owns Mère-grand pack transfers while Unity is backgrounded or the screen is off. */
class MereGrandDownloadService : Service() {
    private val executor: ExecutorService = Executors.newSingleThreadExecutor()
    private var transfer: Future<*>? = null
    private var activePayload: String? = null
    private var wakeLock: PowerManager.WakeLock? = null
    private val cancelled = AtomicBoolean(false)

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        val prefs = getSharedPreferences(PREFS, Context.MODE_PRIVATE)
        val payload = intent?.getStringExtra(EXTRA_PAYLOAD)
            ?: prefs.getString(KEY_PAYLOAD, null)
        if (payload.isNullOrBlank()) {
            stopSelf(startId)
            return START_NOT_STICKY
        }

        ensureChannel()
        cancelled.set(false)
        startForegroundCompat(notification("Préparation du téléchargement", 0, 0, 0.0))
        synchronized(this) {
            if (transfer?.isDone == false && activePayload == payload) return START_STICKY
            if (transfer?.isDone == false) {
                publishState(JSONObject().put("running", false).put("complete", false)
                    .put("error", "Un autre téléchargement est déjà en cours.").toString())
                stopForeground(STOP_FOREGROUND_REMOVE)
                stopSelf(startId)
                return START_NOT_STICKY
            }
            activePayload = payload
            prefs.edit().putString(KEY_PAYLOAD, payload).commit()
            publishState(JSONObject().put("running", true).put("complete", false)
                .put("error", "").put("bytesDone", 0).put("totalBytes", 0)
                .put("speedBytesPerSecond", 0).put("activeName", "")
                .put("activeBytes", 0).put("completedFiles", JSONArray()).toString())
            acquireWakeLock()
            transfer = executor.submit { downloadBatch(payload, startId) }
        }
        return START_STICKY
    }

    private fun downloadBatch(payload: String, startId: Int) {
        val completed = JSONArray()
        var finishTitle: String? = null
        var finishError = false
        try {
            val job = JSONObject(payload)
            val title = job.optString("title", "Téléchargement du jeu")
            val root = checkedRoot(job.getString("root"))
            val parts = job.getJSONArray("parts")
            var total = 0L
            for (i in 0 until parts.length()) total += parts.getJSONObject(i).getLong("bytes")
            var done = 0L
            var lastBytes = 0L
            var lastSample = SystemClock.elapsedRealtime()
            var networkBytes = 0L
            var speed = 0.0
            publishState(state(true, false, "", done, total, speed, "", 0, completed))

            for (i in 0 until parts.length()) {
                if (cancelled.get() || Thread.currentThread().isInterrupted) throw InterruptedException()
                val part = parts.getJSONObject(i)
                val name = part.getString("name")
                val bytes = part.getLong("bytes")
                val digest = part.optString("sha256", "").lowercase(Locale.ROOT)
                val destination = safeFile(root, name)
                destination.parentFile?.mkdirs()

                if (isValid(destination, bytes, digest)) {
                    done += bytes
                    completed.put(name)
                    publishState(state(true, false, "", done, total, speed, "", 0, completed))
                    updateNotification(title, done, total, speed, i + 1, parts.length())
                    continue
                }
                if (destination.exists()) destination.delete()

                val partial = File(destination.parentFile, destination.name + ".part")
                if (partial.length() > bytes) partial.delete()
                if (partial.length() == bytes && isValid(partial, bytes, digest)) {
                    moveIntoPlace(partial, destination)
                    done += bytes
                    completed.put(name)
                    continue
                }

                val urlText = part.getString("url")
                require(urlText.startsWith("https://mordeviel.newtechnologiestg.com/")) {
                    "Adresse de pack refusée."
                }
                val offset = partial.length()
                val connection = (URL(urlText).openConnection() as HttpURLConnection).apply {
                    connectTimeout = 30_000
                    readTimeout = 180_000
                    instanceFollowRedirects = true
                    if (offset > 0) setRequestProperty("Range", "bytes=$offset-")
                }
                var active = 0L
                try {
                    val status = connection.responseCode
                    require(connection.url.protocol.equals("https", ignoreCase = true) &&
                        connection.url.host.equals("mordeviel.newtechnologiestg.com", ignoreCase = true)) {
                        "Redirection du serveur de téléchargement refusée."
                    }
                    val append = offset > 0 && status == HttpURLConnection.HTTP_PARTIAL
                    if (status != HttpURLConnection.HTTP_OK && !append) {
                        throw IllegalStateException("Téléchargement refusé (HTTP $status).")
                    }
                    if (append) {
                        val contentRange = connection.getHeaderField("Content-Range") ?: ""
                        require(contentRange.startsWith("bytes $offset-")) {
                            "Le serveur n’a pas repris le fichier au bon emplacement."
                        }
                    }
                    if (!append && partial.exists()) partial.delete()
                    FileOutputStream(partial, append).use { output ->
                        connection.inputStream.use { input ->
                            val buffer = ByteArray(64 * 1024)
                            var lastUi = SystemClock.elapsedRealtime()
                            while (true) {
                                if (cancelled.get() || Thread.currentThread().isInterrupted)
                                    throw InterruptedException()
                                val count = input.read(buffer)
                                if (count < 0) break
                                output.write(buffer, 0, count)
                                active += count
                                networkBytes += count
                                val now = SystemClock.elapsedRealtime()
                                if (now - lastSample >= 1000) {
                                    speed = (networkBytes - lastBytes).coerceAtLeast(0) * 1000.0 / (now - lastSample)
                                    lastBytes = networkBytes
                                    lastSample = now
                                }
                                if (now - lastUi >= 500) {
                                    val received = (offset.takeIf { append } ?: 0L) + active
                                    val currentDone = done + received
                                    publishState(state(true, false, "", done, total, speed,
                                        name, received, completed))
                                    updateNotification(title, currentDone, total, speed, i + 1, parts.length())
                                    lastUi = now
                                }
                            }
                        }
                    }
                } finally {
                    connection.disconnect()
                }

                if (!isValid(partial, bytes, digest)) {
                    throw IllegalStateException("Le fichier reçu est incomplet ou invalide : $name")
                }
                moveIntoPlace(partial, destination)
                done += bytes
                completed.put(name)
                publishState(state(true, false, "", done, total, speed, "", 0, completed))
                updateNotification(title, done, total, speed, i + 1, parts.length())
            }

            publishState(state(false, true, "", total, total, speed, "", 0, completed))
            finishTitle = title
        } catch (error: InterruptedException) {
            Thread.currentThread().interrupt()
            publishState(state(false, false, "Téléchargement interrompu. Les morceaux reçus sont conservés.", 0, 0, 0.0, "", 0, completed))
            finishError = true
        } catch (error: Exception) {
            publishState(state(false, false, error.message ?: "Échec du téléchargement.", 0, 0, 0.0, "", 0, completed))
            finishError = true
        } finally {
            releaseWakeLock()
            stopForeground(STOP_FOREGROUND_REMOVE)
            if (finishTitle != null) postFinishedNotification(finishTitle!!)
            else if (finishError) postErrorNotification()
            stopSelf(startId)
        }
    }

    private fun checkedRoot(raw: String): File {
        val root = File(raw).canonicalFile
        val external = getExternalFilesDir(null)?.canonicalFile
        val internal = filesDir.canonicalFile
        val safe = listOfNotNull(external, internal).any { base ->
            root.path.startsWith(base.path + File.separator)
        }
        require(safe && root.path.endsWith("${File.separator}clairiere${File.separator}" + root.name)) {
            "Dossier de téléchargement hors stockage privé."
        }
        if (!root.exists()) require(root.mkdirs()) { "Stockage inaccessible." }
        return root
    }

    private fun safeFile(root: File, name: String): File {
        require(name.isNotBlank() && !name.startsWith("/") && !name.contains('\\'))
        require(name.split('/').none { it.isBlank() || it == "." || it == ".." || it.contains(':') })
        val file = File(root, name).canonicalFile
        require(file.path.startsWith(root.path + File.separator)) { "Nom de fichier invalide." }
        return file
    }

    private fun isValid(file: File, expected: Long, expectedSha: String): Boolean {
        if (!file.isFile || file.length() != expected) return false
        if (expectedSha.isBlank()) return true
        if (!expectedSha.matches(Regex("[a-f0-9]{64}"))) return false
        val digest = MessageDigest.getInstance("SHA-256")
        file.inputStream().buffered().use { input ->
            val buffer = ByteArray(64 * 1024)
            while (true) {
                val count = input.read(buffer)
                if (count < 0) break
                digest.update(buffer, 0, count)
            }
        }
        return digest.digest().joinToString("") { "%02x".format(it) } == expectedSha
    }

    private fun moveIntoPlace(source: File, destination: File) {
        if (destination.exists() && !destination.delete()) throw IllegalStateException("Impossible de remplacer un fichier du pack.")
        if (!source.renameTo(destination)) throw IllegalStateException("Impossible d’enregistrer un fichier du pack.")
    }

    private fun state(
        running: Boolean, complete: Boolean, error: String, done: Long, total: Long,
        speed: Double, activeName: String, activeBytes: Long, completed: JSONArray,
    ) = JSONObject().put("running", running).put("complete", complete).put("error", error)
        .put("bytesDone", done).put("totalBytes", total).put("speedBytesPerSecond", speed)
        .put("activeName", activeName).put("activeBytes", activeBytes)
        .put("completedFiles", completed).toString()

    private fun publishState(value: String) {
        getSharedPreferences(PREFS, Context.MODE_PRIVATE).edit().putString(KEY_STATE, value).commit()
    }

    private fun ensureChannel() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            getSystemService(NotificationManager::class.java).createNotificationChannel(
                NotificationChannel(CHANNEL, "Téléchargement de la clairière", NotificationManager.IMPORTANCE_LOW)
                    .apply { description = "Progression des fichiers de La Soirée de Mère-grand" }
            )
        }
    }

    private fun startForegroundCompat(notification: Notification) {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            startForeground(NOTIFICATION_ID, notification, ServiceInfo.FOREGROUND_SERVICE_TYPE_DATA_SYNC)
        } else startForeground(NOTIFICATION_ID, notification)
    }

    private fun notification(title: String, done: Long, total: Long, speed: Double,
                             ongoing: Boolean = true): Notification {
        val open = Intent().setClassName(packageName, "com.unity3d.player.UnityPlayerGameActivity")
            .addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP or Intent.FLAG_ACTIVITY_CLEAR_TOP)
        val pending = PendingIntent.getActivity(this, 940021, open,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
        val percent = if (total > 0) ((done * 100 / total).toInt()).coerceIn(0, 100) else 0
        val text = when {
            title.endsWith(" terminé") -> "Téléchargement terminé. Touche pour revenir à Mordeviel."
            title == "Téléchargement interrompu" -> "Reviens dans Mordeviel pour reprendre le transfert."
            total > 0 -> "$percent % · ${formatSpeed(speed)}"
            else -> "Préparation du transfert…"
        }
        val builder = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O)
            Notification.Builder(this, CHANNEL) else Notification.Builder(this)
        builder.setSmallIcon(R.drawable.ic_social_wolf)
            .setContentTitle(title).setContentText(text).setSubText("Touche pour revenir à Mordeviel")
            .setContentIntent(pending).setOngoing(ongoing).setOnlyAlertOnce(true)
            .setCategory(Notification.CATEGORY_SERVICE)
        when {
            title.endsWith(" terminé") -> builder.setProgress(100, 100, false)
            title == "Téléchargement interrompu" -> Unit
            else -> builder.setProgress(100, percent, total <= 0)
        }
        return builder.build()
    }

    private fun updateNotification(title: String, done: Long, total: Long, speed: Double, index: Int, count: Int) {
        getSystemService(NotificationManager::class.java).notify(
            NOTIFICATION_ID,
            notification("$title · fichier $index/$count", done, total, speed),
        )
    }

    private fun postFinishedNotification(title: String) {
        getSystemService(NotificationManager::class.java).notify(
            NOTIFICATION_ID,
            notification("$title terminé", 0, 0, 0.0, ongoing = false),
        )
    }

    private fun postErrorNotification() {
        getSystemService(NotificationManager::class.java).notify(
            NOTIFICATION_ID,
            notification("Téléchargement interrompu", 0, 0, 0.0, ongoing = false),
        )
    }

    private fun formatSpeed(bytes: Double): String = when {
        bytes >= 1024 * 1024 -> String.format(Locale.FRANCE, "%.1f Mo/s", bytes / (1024 * 1024))
        bytes >= 1024 -> String.format(Locale.FRANCE, "%.0f Ko/s", bytes / 1024)
        bytes > 0 -> String.format(Locale.FRANCE, "%.0f o/s", bytes)
        else -> "— Mo/s"
    }

    private fun acquireWakeLock() {
        if (wakeLock?.isHeld == true) return
        wakeLock = (getSystemService(POWER_SERVICE) as PowerManager)
            .newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, "Mordeviel:MereGrandDownload")
            .apply { acquire(6 * 60 * 60 * 1000L) }
    }

    private fun releaseWakeLock() {
        if (wakeLock?.isHeld == true) wakeLock?.release()
        wakeLock = null
    }

    override fun onTimeout(startId: Int, fgsType: Int) {
        cancelled.set(true)
        releaseWakeLock()
        stopSelf(startId)
    }

    override fun onDestroy() {
        cancelled.set(true)
        releaseWakeLock()
        executor.shutdownNow()
        super.onDestroy()
    }

    override fun onBind(intent: Intent?): IBinder? = null

    companion object {
        const val PREFS = "meregrand_background_download_v1"
        const val KEY_STATE = "state"
        const val KEY_PAYLOAD = "payload"
        const val EXTRA_PAYLOAD = "payload"
        private const val CHANNEL = "meregrand_downloads_v1"
        private const val NOTIFICATION_ID = 940021
    }
}

/** Small JNI bridge callable from the embedded Unity player. */
object MereGrandDownloadBridge {
    @JvmStatic
    fun start(context: Context, payload: String): Boolean {
        val prefs = context.getSharedPreferences(MereGrandDownloadService.PREFS, Context.MODE_PRIVATE)
        val sameJob = prefs.getString(MereGrandDownloadService.KEY_PAYLOAD, null) == payload
        val previous = prefs.getString(MereGrandDownloadService.KEY_STATE, "") ?: ""
        val previousState = try { JSONObject(previous) } catch (_: Exception) { JSONObject() }
        val alreadyRunning = previousState.optBoolean("running", false)
        val alreadyComplete = previousState.optBoolean("complete", false)
        if (alreadyRunning && !sameJob) return false
        if (!sameJob || (!alreadyRunning && !alreadyComplete)) {
            prefs.edit().putString(MereGrandDownloadService.KEY_PAYLOAD, payload)
                .putString(MereGrandDownloadService.KEY_STATE,
                    JSONObject().put("running", true).put("complete", false).put("error", "")
                        .put("bytesDone", 0).put("totalBytes", 0).put("speedBytesPerSecond", 0)
                        .put("activeName", "").put("activeBytes", 0).put("completedFiles", JSONArray()).toString())
                .commit()
        }
        val intent = Intent(context, MereGrandDownloadService::class.java)
            .putExtra(MereGrandDownloadService.EXTRA_PAYLOAD, payload)
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) context.startForegroundService(intent)
        else context.startService(intent)
        return true
    }

    @JvmStatic
    fun snapshot(context: Context): String = context
        .getSharedPreferences(MereGrandDownloadService.PREFS, Context.MODE_PRIVATE)
        .getString(MereGrandDownloadService.KEY_STATE, "") ?: ""
}
