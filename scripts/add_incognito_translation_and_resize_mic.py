from pathlib import Path
import sys

root = Path(sys.argv[1])
path = root / "app/src/main/java/com/azktek/browser/MainActivity.kt"
s = path.read_text(encoding="utf-8")

# Slightly reduce the golden microphone drawing while keeping its full touch target.
old = """                val cx = width / 2f
                val cy = height / 2f
                val unit = dp(1).toFloat()
                canvas.drawCircle(cx, cy, 17f * unit, haloPaint)"""
new = """                val cx = width / 2f
                val cy = height / 2f
                val unit = dp(1).toFloat()
                canvas.save()
                canvas.scale(0.86f, 0.86f, cx, cy)
                canvas.drawCircle(cx, cy, 17f * unit, haloPaint)"""
if old in s:
    s = s.replace(old, new, 1)
    end = """                canvas.drawLine(cx - 6f * unit, cy + 17f * unit, cx + 6f * unit, cy + 17f * unit, micPaint)
            }"""
    if s.count(end) != 1:
        raise SystemExit("Could not safely locate the end of the golden microphone drawing")
    s = s.replace(end, """                canvas.drawLine(cx - 6f * unit, cy + 17f * unit, cx + 6f * unit, cy + 17f * unit, micPaint)
                canvas.restore()
            }""", 1)
elif "canvas.scale(0.86f, 0.86f, cx, cy)" not in s:
    raise SystemExit("Golden microphone drawing was not found")
s = s.replace("FrameLayout.LayoutParams(dp(48), -1, Gravity.END or Gravity.CENTER_VERTICAL)",
              "FrameLayout.LayoutParams(dp(42), -1, Gravity.END or Gravity.CENTER_VERTICAL)", 1)

# Persist the translation preference and retain the source URL while a page is translated.
if "private var translationEnabled" not in s:
    s = s.replace("    private var incognitoMode = false",
                  "    private var incognitoMode = false\n    private var translationEnabled = true\n    private var untranslatedPageUrl: String? = null", 1)
if "private fun translateCurrentPage()" not in s:
    marker = "    private fun showMenu() {"
    helper = """    private fun translateCurrentPage() {
        if (!translationEnabled) {
            Toast.makeText(this, "Page translation is turned off", Toast.LENGTH_SHORT).show()
            return
        }
        val pageUrl = web.url ?: run {
            Toast.makeText(this, "Open a webpage first", Toast.LENGTH_SHORT).show()
            return
        }
        if (pageUrl.startsWith("https://translate.google.com/translate?")) {
            Toast.makeText(this, "This page is already in translation view", Toast.LENGTH_SHORT).show()
            return
        }
        untranslatedPageUrl = pageUrl
        val targetLanguage = Locale.getDefault().language.ifBlank { "en" }
        val encodedUrl = URLEncoder.encode(pageUrl, "UTF-8")
        web.loadUrl("https://translate.google.com/translate?sl=auto&tl=$targetLanguage&u=$encodedUrl")
    }

    private fun togglePageTranslation() {
        translationEnabled = !translationEnabled
        prefs.edit().putBoolean("translation_enabled", translationEnabled).apply()
        if (!translationEnabled) {
            val original = untranslatedPageUrl
            if (original != null) web.loadUrl(original)
            untranslatedPageUrl = null
        }
        Toast.makeText(this, if (translationEnabled) "Page translation enabled" else "Page translation disabled", Toast.LENGTH_SHORT).show()
    }

"""
    if s.count(marker) != 1:
        raise SystemExit("Could not find showMenu insertion point")
    s = s.replace(marker, helper + marker, 1)

if '"文   Translate this page"' not in s:
    s = s.replace('"✦   Alice AI", "▧   Background Gallery"',
                  '"✦   Alice AI", "▧   Background Gallery", "文   Translate this page", if (translationEnabled) "🌐   Translation: ON" else "🌐   Translation: OFF"', 1)
if '11 -> togglePageTranslation()' not in s:
    s = s.replace('                9 -> showBackgroundGallery()',
                  '                9 -> showBackgroundGallery()\n                10 -> translateCurrentPage()\n                11 -> togglePageTranslation()', 1)
if '(8..11).forEach' not in s:
    s = s.replace('(8..9).forEach { index ->', '(8..11).forEach { index ->', 1)
    s = s.replace('''        repeat(2) {
            specialRow.addView(View(this), LinearLayout.LayoutParams(0, dp(112), 1f))
        }
''', '', 1)

# Load the saved preference on startup.
if 'translationEnabled = prefs.getBoolean("translation_enabled", true)' not in s:
    s = s.replace('        history.addAll(prefs.getStringSet("history", emptySet()) ?: emptySet())',
                  '        translationEnabled = prefs.getBoolean("translation_enabled", true)\n        history.addAll(prefs.getStringSet("history", emptySet()) ?: emptySet())', 1)

path.write_text(s, encoding="utf-8")
print("Reduced golden mic size and added page translation ON/OFF menu controls.")