import pathlib
import sys

workspace = pathlib.Path(sys.argv[1])
matches = list(workspace.glob("*/app/src/main/java/com/azktek/browser/MainActivity.kt"))
if not matches:
    matches = list(workspace.glob("app/src/main/java/com/azktek/browser/MainActivity.kt"))
if len(matches) != 1:
    raise SystemExit(f"Expected one MainActivity.kt, found {len(matches)}")
path = matches[0]
source = path.read_text(encoding="utf-8")

start = source.index("    private fun openDownloads()")
end = source.index("    private data class DownloadEntry", start)
new_downloads = r'''    private fun openDownloads() {
        val directory = getExternalFilesDir(android.os.Environment.DIRECTORY_DOWNLOADS)
            ?: java.io.File(filesDir, "Downloads").apply { mkdirs() }
        val pageBackground = Color.rgb(9, 9, 10)
        val cardColor = Color.rgb(27, 27, 30)
        val textPrimary = Color.rgb(238, 238, 238)
        val textSecondary = Color.rgb(190, 190, 190)
        var searchQuery = ""
        lateinit var render: () -> Unit
        val page = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setBackgroundColor(pageBackground) }
        if (downloadsSystemUiVisibility == null) downloadsSystemUiVisibility = window.decorView.systemUiVisibility
        val header = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            setPadding(dp(20), dp(8), dp(12), dp(8))
        }
        header.addView(TextView(this).apply {
            text = "Downloads"; textSize = 24f
            typeface = Typeface.create("sans-serif-medium", Typeface.NORMAL)
            setTextColor(textPrimary)
        }, LinearLayout.LayoutParams(0, -2, 1f))
        header.addView(TextView(this).apply {
            text = "⌕"; textSize = 26f; gravity = Gravity.CENTER; setTextColor(textSecondary)
            setOnClickListener {
                val input = EditText(this@MainActivity).apply { hint = "Search downloads"; setSingleLine(true) }
                AlertDialog.Builder(this@MainActivity).setTitle("Search downloads").setView(input)
                    .setNegativeButton("Cancel", null)
                    .setPositiveButton("Search") { _, _ -> searchQuery = input.text.toString().trim(); render() }.show()
            }
        }, LinearLayout.LayoutParams(dp(44), dp(48)))
        header.addView(TextView(this).apply {
            text = "×"; textSize = 26f; gravity = Gravity.CENTER; setTextColor(textSecondary)
            setOnClickListener {
                restoreDownloadsSystemBars()
                setContentView(root)
                applySystemBarInsets(root)
            }
        }, LinearLayout.LayoutParams(dp(44), dp(48)))
        page.addView(header, LinearLayout.LayoutParams(-1, dp(64)))
        page.addView(TextView(this).apply {
            text = "Downloads are saved in AZKTEK; images also appear in Gallery"; textSize = 13f
            setTextColor(textSecondary); setPadding(dp(20), dp(4), dp(20), dp(14))
        })
        val scroll = ScrollView(this)
        val results = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(dp(16), 0, dp(16), dp(24)) }
        scroll.addView(results)
        page.addView(scroll, LinearLayout.LayoutParams(-1, 0, 1f))

        render = renderBlock@ {
            results.removeAllViews()
            val files = directory.listFiles()?.filter { it.isFile && !it.name.endsWith(".part") }
                ?.sortedByDescending { it.lastModified() }.orEmpty()
                .filter { it.name.contains(searchQuery, ignoreCase = true) }
            if (files.isEmpty()) {
                results.addView(TextView(this).apply {
                    text = if (searchQuery.isBlank()) "You’ll find your downloads here" else "No matching downloads"
                    textSize = 16f; gravity = Gravity.CENTER; setTextColor(textSecondary)
                    setPadding(0, dp(88), 0, dp(88))
                })
                return@renderBlock
            }
            files.forEach { file ->
                val row = LinearLayout(this).apply {
                    orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL
                    setPadding(dp(12), dp(10), dp(8), dp(10)); background = rounded(cardColor, 14)
                }
                val details = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
                details.addView(TextView(this).apply {
                    text = file.name; textSize = 14f; maxLines = 1
                    ellipsize = android.text.TextUtils.TruncateAt.END; setTextColor(textPrimary)
                })
                details.addView(TextView(this).apply {
                    text = android.text.format.Formatter.formatFileSize(this@MainActivity, file.length()) +
                        " · " + android.text.format.DateUtils.getRelativeTimeSpanString(file.lastModified())
                    textSize = 12f; setTextColor(textSecondary)
                })
                row.addView(details, LinearLayout.LayoutParams(0, -2, 1f))
                row.setOnClickListener {
                    home = false
                    val mimeType = java.net.URLConnection.guessContentTypeFromName(file.name) ?: "application/octet-stream"
                    if (mimeType.startsWith("image/")) {
                        val encodedImage = android.util.Base64.encodeToString(file.readBytes(), android.util.Base64.NO_WRAP)
                        val imageHtml = "<html><meta name='viewport' content='width=device-width, initial-scale=1'><body style='margin:0;background:#111;display:flex;align-items:center;justify-content:center;min-height:100vh'><img style='max-width:100%;max-height:100vh;object-fit:contain' src='data:" + mimeType + ";base64," + encodedImage + "'></body></html>"
                        address.setText(file.name)
                        web.loadDataWithBaseURL("https://azktek.local/", imageHtml, "text/html", "UTF-8", null)
                    } else {
                        android.widget.Toast.makeText(this, "This file type cannot be previewed inside the browser yet.", android.widget.Toast.LENGTH_LONG).show()
                        return@setOnClickListener
                    }
                    restoreDownloadsSystemBars()
                    setContentView(root)
                    applySystemBarInsets(root)
                }
                row.addView(TextView(this).apply {
                    text = "⋮"; textSize = 24f; gravity = Gravity.CENTER; setTextColor(textSecondary)
                    setOnClickListener { anchor ->
                        PopupMenu(this@MainActivity, anchor).apply {
                            menu.add("Open")
                            menu.add("Remove")
                            setOnMenuItemClickListener { item ->
                                when (item.title.toString()) {
                                    "Open" -> row.performClick()
                                    "Remove" -> AlertDialog.Builder(this@MainActivity).setTitle("Remove download?")
                                        .setMessage(file.name).setNegativeButton("Cancel", null)
                                        .setPositiveButton("Remove") { _, _ -> file.delete(); render() }.show()
                                }
                                true
                            }
                        }.show()
                    }
                }, LinearLayout.LayoutParams(dp(40), dp(48)))
                results.addView(row, LinearLayout.LayoutParams(-1, dp(68)).apply { setMargins(0, dp(4), 0, dp(4)) })
            }
        }
        render()
        setContentView(page)
        applySystemBarInsets(page)
        window.statusBarColor = pageBackground
        window.navigationBarColor = pageBackground
    }

'''
source = source[:start] + new_downloads + source[end:]

start = source.index("    private fun startInAppDownload(")
end = source.index("    private fun shareContextTarget(", start)
new_download = r'''    private fun startInAppDownload(
        target: String,
        userAgent: String?,
        contentDisposition: String?,
        mimeType: String?
    ) {
        val uri = Uri.parse(target)
        val scheme = uri.scheme
        if (scheme != "http" && scheme != "https") {
            Toast.makeText(this, "Only HTTP and HTTPS downloads are supported", Toast.LENGTH_LONG).show()
            return
        }
        val guessedName = URLUtil.guessFileName(target, contentDisposition, mimeType)
            .replace(Regex("[\\\\/:*?\"<>|]"), "_").ifBlank { "download" }
        val directory = getExternalFilesDir(android.os.Environment.DIRECTORY_DOWNLOADS)
            ?: java.io.File(filesDir, "Downloads").apply { mkdirs() }
        directory.mkdirs()
        val effectiveUserAgent: String = userAgent ?: "Mozilla/5.0 (Linux; Android) AppleWebKit/537.36 Chrome/120.0 Mobile Safari/537.36"
        val requestReferer: String? = web.url

        Thread {
            var connection: java.net.HttpURLConnection? = null
            var temporary: java.io.File? = null
            try {
                var currentUrl = target
                var referer = requestReferer
                var redirects = 0
                while (true) {
                    val currentConnection = (java.net.URL(currentUrl).openConnection() as java.net.HttpURLConnection).apply {
                        instanceFollowRedirects = false
                        connectTimeout = 30000
                        readTimeout = 120000
                        requestMethod = "GET"
                        setRequestProperty("Accept-Encoding", "identity")
                        setRequestProperty("Accept", "*/*")
                        setRequestProperty("Connection", "keep-alive")
                        effectiveUserAgent?.let { setRequestProperty("User-Agent", it) }
                        CookieManager.getInstance().getCookie(currentUrl)?.let { setRequestProperty("Cookie", it) }
                        referer?.let { setRequestProperty("Referer", it) }
                    }
                    connection = currentConnection
                    val code = currentConnection.responseCode
                    if (code == 301 || code == 302 || code == 303 || code == 307 || code == 308) {
                        val location = currentConnection.getHeaderField("Location")
                            ?: throw java.io.IOException("Server redirected without a destination")
                        currentConnection.disconnect()
                        redirects++
                        if (redirects > 10) throw java.io.IOException("Too many download redirects")
                        referer = currentUrl
                        currentUrl = java.net.URL(java.net.URL(currentUrl), location).toString()
                        continue
                    }
                    if (code != java.net.HttpURLConnection.HTTP_OK && code != java.net.HttpURLConnection.HTTP_PARTIAL) {
                        val detail = try {
                            currentConnection.errorStream?.bufferedReader()?.use { it.readText().take(240) }
                        } catch (_: Exception) { "" }
                        throw java.io.IOException("HTTP $code" + if (detail.isNullOrBlank()) "" else ": $detail")
                    }
                    break
                }

                var response = connection ?: throw java.io.IOException("No download connection")
                val serverName = URLUtil.guessFileName(
                    currentUrl,
                    response.getHeaderField("Content-Disposition") ?: contentDisposition,
                    response.contentType ?: mimeType
                ).replace(Regex("[\\\\/:*?\"<>|]"), "_").ifBlank { guessedName }
                var finalName = serverName
                val base = serverName.substringBeforeLast('.', serverName)
                val extension = serverName.substringAfterLast('.', "").let { if (it.isBlank()) "" else ".$it" }
                var suffix = 1
                while (java.io.File(directory, finalName).exists()) {
                    finalName = "$base ($suffix)$extension"
                    suffix++
                }
                temporary = java.io.File(directory, "$finalName.part")
                var completed = false
                var lastFailure: Exception? = null
                for (attempt in 0..4) {
                    val existingBytes = temporary!!.length()
                    try {
                        if (attempt > 0) {
                            response.disconnect()
                            response = (java.net.URL(currentUrl).openConnection() as java.net.HttpURLConnection).apply {
                                instanceFollowRedirects = true
                                connectTimeout = 45000
                                readTimeout = 180000
                                requestMethod = "GET"
                                setRequestProperty("Accept-Encoding", "identity")
                                setRequestProperty("Accept", "*/*")
                                setRequestProperty("Connection", "keep-alive")
                                setRequestProperty("User-Agent", effectiveUserAgent)
                                CookieManager.getInstance().getCookie(currentUrl)?.let { setRequestProperty("Cookie", it) }
                                referer?.let { setRequestProperty("Referer", it) }
                                if (existingBytes > 0L) setRequestProperty("Range", "bytes=$existingBytes-")
                            }
                            connection = response
                            val retryCode = response.responseCode
                            if (retryCode != java.net.HttpURLConnection.HTTP_OK &&
                                retryCode != java.net.HttpURLConnection.HTTP_PARTIAL) {
                                throw java.io.IOException("HTTP $retryCode while retrying download")
                            }
                            if (existingBytes > 0L && retryCode == java.net.HttpURLConnection.HTTP_OK) {
                                temporary!!.writeBytes(byteArrayOf())
                            } else if (existingBytes > 0L && retryCode == java.net.HttpURLConnection.HTTP_PARTIAL) {
                                val range = response.getHeaderField("Content-Range") ?: ""
                                if (!range.startsWith("bytes $existingBytes-")) {
                                    temporary!!.writeBytes(byteArrayOf())
                                    throw java.io.IOException("Server returned an invalid resume range")
                                }
                            }
                        }
                        val append = temporary!!.length() > 0L &&
                            response.responseCode == java.net.HttpURLConnection.HTTP_PARTIAL
                        val expectedPartLength = response.getHeaderFieldLong("Content-Length", -1L)
                        var receivedPart = 0L
                        response.inputStream.use { input ->
                            java.io.FileOutputStream(temporary!!, append).buffered(65536).use { output ->
                                val buffer = ByteArray(65536)
                                while (true) {
                                    val count = input.read(buffer)
                                    if (count < 0) break
                                    output.write(buffer, 0, count)
                                    receivedPart += count
                                }
                                output.flush()
                            }
                        }
                        if (expectedPartLength >= 0L && receivedPart != expectedPartLength) {
                            throw java.io.IOException("Transfer interrupted ($receivedPart of $expectedPartLength bytes received)")
                        }
                        completed = true
                        break
                    } catch (transferError: Exception) {
                        lastFailure = transferError
                        if (attempt == 4) break
                        try { response.disconnect() } catch (_: Exception) {}
                        try { Thread.sleep(1000L * (attempt + 1)) } catch (_: InterruptedException) {
                            Thread.currentThread().interrupt()
                            throw java.io.IOException("Download cancelled")
                        }
                    }
                }
                if (!completed) throw java.io.IOException(
                    "Video download interrupted after 5 attempts: " +
                        (lastFailure?.localizedMessage ?: "connection aborted")
                )
                val destination = java.io.File(directory, finalName)
                if (!temporary!!.renameTo(destination)) throw java.io.IOException("Could not save the downloaded file")

                val savedMime = response.contentType?.substringBefore(";")
                    ?: java.net.URLConnection.guessContentTypeFromName(finalName)
                    ?: "application/octet-stream"
                if (savedMime.startsWith("image/")) {
                    try {
                        if (android.os.Build.VERSION.SDK_INT >= 29) {
                            val values = android.content.ContentValues().apply {
                                put(android.provider.MediaStore.Images.Media.DISPLAY_NAME, finalName)
                                put(android.provider.MediaStore.Images.Media.MIME_TYPE, savedMime)
                                put(android.provider.MediaStore.Images.Media.RELATIVE_PATH, android.os.Environment.DIRECTORY_PICTURES + "/AZKTEK")
                                put(android.provider.MediaStore.Images.Media.IS_PENDING, 1)
                            }
                            val imageUri = contentResolver.insert(android.provider.MediaStore.Images.Media.EXTERNAL_CONTENT_URI, values)
                                ?: throw java.io.IOException("Could not add image to Gallery")
                            try {
                                contentResolver.openOutputStream(imageUri)?.use { output ->
                                    destination.inputStream().use { input -> input.copyTo(output) }
                                } ?: throw java.io.IOException("Could not write image to Gallery")
                                val ready = android.content.ContentValues().apply {
                                    put(android.provider.MediaStore.Images.Media.IS_PENDING, 0)
                                }
                                contentResolver.update(imageUri, ready, null, null)
                            } catch (galleryError: Exception) {
                                contentResolver.delete(imageUri, null, null)
                                throw galleryError
                            }
                        } else {
                            android.media.MediaScannerConnection.scanFile(
                                this, arrayOf(destination.absolutePath), arrayOf(savedMime), null
                            )
                        }
                    } catch (galleryError: Exception) {
                        android.util.Log.e("AZKTEK_DOWNLOAD", "Gallery publishing failed", galleryError)
                    }
                }
                runOnUiThread {
                    val message = if (savedMime.startsWith("image/")) "Image downloaded and saved to Gallery/AZKTEK"
                        else "Downloaded: " + finalName
                    Toast.makeText(this, message, Toast.LENGTH_LONG).show()
                    if (downloadsSystemUiVisibility != null) openDownloads()
                }
            } catch (error: Exception) {
                temporary?.delete()
                android.util.Log.e("AZKTEK_DOWNLOAD", "In-app download failed: " + target, error)
                runOnUiThread {
                    Toast.makeText(this, "Download failed: " + (error.localizedMessage ?: "network error"), Toast.LENGTH_LONG).show()
                }
            } finally {
                connection?.disconnect()
            }
        }.start()
        Toast.makeText(this, "Downloading inside AZKTEK…", Toast.LENGTH_SHORT).show()
    }

'''
source = source[:start] + new_download + source[end:]

# Request Android's supported shared-media/storage permissions on first launch.
permission_anchor = "        if (Build.VERSION.SDK_INT >= 33) requested.add(android.Manifest.permission.POST_NOTIFICATIONS)"
permission_add = """        if (Build.VERSION.SDK_INT >= 33) {
            requested.add(android.Manifest.permission.READ_MEDIA_IMAGES)
            requested.add(android.Manifest.permission.READ_MEDIA_VIDEO)
            requested.add(android.Manifest.permission.READ_MEDIA_AUDIO)
            requested.add(android.Manifest.permission.POST_NOTIFICATIONS)
        } else {
            requested.add(android.Manifest.permission.READ_EXTERNAL_STORAGE)
            if (Build.VERSION.SDK_INT <= 28) requested.add(android.Manifest.permission.WRITE_EXTERNAL_STORAGE)
        }
"""
if permission_anchor not in source:
    raise SystemExit("Could not find initial permission insertion point")
source = source.replace(permission_anchor, permission_add, 1)
ui_anchor = '        permissionRow("⌖", "Location", "GPS and location-aware websites")'
ui_add = '''        permissionRow("▣", "Photos, videos and files", "Access shared media when you choose to use it")
        permissionRow("⌖", "Location", "GPS and location-aware websites")
'''
if ui_anchor not in source:
    raise SystemExit("Could not find permission UI insertion point")
source = source.replace(ui_anchor, ui_add, 1)
path.write_text(source, encoding="utf-8")

manifest = path.parents[4] / "AndroidManifest.xml"
manifest_text = manifest.read_text(encoding="utf-8")
manifest_anchor = '    <uses-permission android:name="android.permission.INTERNET"/>'
manifest_add = '''    <uses-permission android:name="android.permission.INTERNET"/>
    <uses-permission android:name="android.permission.READ_EXTERNAL_STORAGE" android:maxSdkVersion="32"/>
    <uses-permission android:name="android.permission.WRITE_EXTERNAL_STORAGE" android:maxSdkVersion="28"/>
    <uses-permission android:name="android.permission.READ_MEDIA_IMAGES"/>
    <uses-permission android:name="android.permission.READ_MEDIA_VIDEO"/>
    <uses-permission android:name="android.permission.READ_MEDIA_AUDIO"/>
'''
if manifest_anchor not in manifest_text:
    raise SystemExit("Could not find manifest permission insertion point")
manifest.write_text(manifest_text.replace(manifest_anchor, manifest_add, 1), encoding="utf-8")
print(f"Patched {path} and {manifest}")
