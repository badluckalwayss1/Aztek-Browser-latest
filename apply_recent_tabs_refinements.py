#!/usr/bin/env python3
"""Final responsive Recent Tabs and voice-search refinements."""
from pathlib import Path
import re
import sys

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
matches = list(root.glob("**/app/src/main/java/com/azktek/browser/MainActivity.kt"))
if not matches:
    raise SystemExit("MainActivity.kt not found")
p = matches[0]
s = p.read_text(encoding="utf-8")

# Make the new-tab action synchronous: create a blank tab and render Home directly.
pattern = r"    private fun newTab\(\) \{.*?\n    \}"
replacement = """    private fun newTab() {
        captureTabScreenshot()
        tabs.add("")
        tabPreviews.add(null)
        currentTab = tabs.lastIndex
        web.animate().cancel()
        web.alpha = 1f
        showHome()
        Toast.makeText(this, "New tab", Toast.LENGTH_SHORT).show()
    }"""
s, count = re.subn(pattern, replacement, s, count=1, flags=re.S)
if count != 1:
    raise SystemExit("Could not safely locate newTab(); no changes written")

# Give each Recent Tabs card header a distinct muted matte finish.
old = "setBackgroundColor(Color.rgb(31, 31, 33))"
new = """setBackgroundColor(when (index % 5) {
                    0 -> Color.rgb(43, 44, 47)   // matte graphite
                    1 -> Color.rgb(48, 43, 39)   // muted bronze
                    2 -> Color.rgb(39, 46, 48)   // slate teal
                    3 -> Color.rgb(48, 40, 43)   // muted plum
                    else -> Color.rgb(43, 46, 39) // dark olive
                })"""
if old in s:
    s = s.replace(old, new, 1)
elif "0 -> Color.rgb(43, 44, 47)" not in s:
    raise SystemExit("Recent Tabs title-bar color anchor not found")

# Reduce the drawn microphone and its visual footprint while preserving touch access.
s = s.replace("canvas.scale(0.78f, 0.78f, cx, cy)",
              "canvas.scale(0.58f, 0.58f, cx, cy)")
s = s.replace("FrameLayout.LayoutParams(dp(36), -1, Gravity.END or Gravity.CENTER_VERTICAL)",
              "FrameLayout.LayoutParams(dp(28), -1, Gravity.END or Gravity.CENTER_VERTICAL)")
s = s.replace("LinearLayout.LayoutParams(dp(36), dp(58))",
              "LinearLayout.LayoutParams(dp(28), dp(58))")

# Make the large card carousel fit more reliably on compact and tall phones.
s = s.replace("val width = (screenWidth * 0.72f).toInt()",
              "val width = (screenWidth * 0.68f).toInt()")
s = s.replace("val height = (resources.displayMetrics.heightPixels * 0.59f).toInt()",
              "val height = (resources.displayMetrics.heightPixels * 0.52f).toInt()")

p.write_text(s, encoding="utf-8")
print("Applied immediate Home action, matte card headers, smaller responsive microphones, and Recent Tabs scaling.")
