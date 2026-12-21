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

# Apply the exact five-color palette supplied for Recent Tabs title bars.
palette = """when (index % 5) {
                            0 -> Color.rgb(255, 166, 158) // #FFA69E coral
                            1 -> Color.rgb(250, 243, 221) // #FAF3DD cream
                            2 -> Color.rgb(184, 242, 230) // #B8F2E6 mint
                            3 -> Color.rgb(174, 217, 224) // #AED9E0 pale blue
                            else -> Color.rgb(94, 100, 114) // #5E6472 slate
                        }"""
pattern = r"when \\(index % 5\\) \\{.*?\\n                        \\}"
s, palette_count = re.subn(pattern, palette, s, count=1, flags=re.S)
if palette_count != 1:
    raise SystemExit("Could not locate Recent Tabs title-bar palette block")
s = s.replace(
    "setTextColor(Color.rgb(230, 230, 234))",
    "setTextColor(if (index % 5 == 4) Color.WHITE else Color.rgb(55, 57, 63))",
    1
)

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
