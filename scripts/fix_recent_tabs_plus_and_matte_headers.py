#!/usr/bin/env python3
from pathlib import Path
import sys

root = Path(sys.argv[1])
matches = list(root.glob("**/app/src/main/java/com/azktek/browser/MainActivity.kt"))
if not matches:
    raise SystemExit("MainActivity.kt not found in extracted Android project")
p = matches[0]
s = p.read_text(encoding="utf-8")

old_new_tab = """    private fun newTab() {
        captureTabScreenshot()
        tabs.add(""); tabPreviews.add(null); currentTab = tabs.lastIndex
        web.animate().alpha(0.35f).setDuration(90).withEndAction {
            web.alpha = 1f; showHome()
        }.start()
        Toast.makeText(this, "New tab", Toast.LENGTH_SHORT).show()
    }"""
new_new_tab = """    private fun newTab() {
        captureTabScreenshot()
        tabs.add("")
        tabPreviews.add(null)
        currentTab = tabs.lastIndex
        // Open the AZTEK home screen immediately when the plus button is tapped.
        web.animate().cancel()
        web.alpha = 1f
        showHome()
        Toast.makeText(this, "New tab", Toast.LENGTH_SHORT).show()
    }"""
if old_new_tab in s:
    s = s.replace(old_new_tab, new_new_tab, 1)
elif new_new_tab not in s:
    raise SystemExit("Could not locate the expected newTab() implementation; refusing an unsafe patch")

old_colors = """                    intArrayOf(
                        blend(accent, cardBackground, 0.24f),
                        blend(accent, cardBackground, 0.43f)
                    )"""
new_colors = """                    intArrayOf(
                        blend(accent, Color.BLACK, 0.10f),
                        blend(accent, Color.WHITE, 0.06f)
                    )"""
if old_colors in s:
    s = s.replace(old_colors, new_colors, 1)
elif new_colors not in s:
    raise SystemExit("Could not locate the expected recent-tab header gradient; refusing an unsafe patch")

p.write_text(s, encoding="utf-8")
print(f"Patched recent-tabs behavior and matte header colors: {p}")
