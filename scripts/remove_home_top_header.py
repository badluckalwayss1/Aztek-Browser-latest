from pathlib import Path
import sys

p = Path(sys.argv[1]) / "app/src/main/java/com/azktek/browser/MainActivity.kt"
s = p.read_text(encoding="utf-8")

old = """    private fun updateTopToolbarVisibility() {
        if (!::topToolbar.isInitialized) return
        val shouldShow = home
        if (shouldShow && topToolbar.visibility != View.VISIBLE) {
            topToolbar.visibility = View.VISIBLE
            topToolbar.alpha = 0f
            topToolbar.translationY = -dp(18).toFloat()
            topToolbar.animate().alpha(1f).translationY(0f).setDuration(260)
                .setInterpolator(android.view.animation.DecelerateInterpolator()).start()
        } else if (!shouldShow && topToolbar.visibility == View.VISIBLE) {
            topToolbar.animate().alpha(0f).translationY(-dp(18).toFloat()).setDuration(180)
                .withEndAction { if (!home) topToolbar.visibility = View.GONE }.start()
        }
    }"""
new = """    private fun updateTopToolbarVisibility() {
        // The home-page brand/header row is intentionally removed for a cleaner layout.
        if (::topToolbar.isInitialized) {
            topToolbar.animate().cancel()
            topToolbar.visibility = View.GONE
        }
    }"""
if s.count(old) != 1:
    raise SystemExit(f"Expected one top toolbar visibility function, found {s.count(old)}")
s = s.replace(old, new, 1)
s = s.replace("        topToolbar.visibility = View.VISIBLE", "        topToolbar.visibility = View.GONE", 1)
p.write_text(s, encoding="utf-8")
print("Removed AZKTEK logo, Browse freely, sparkle, dot and overflow header from home and browsing screens.")
