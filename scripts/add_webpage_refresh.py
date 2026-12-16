#!/usr/bin/env python3
"""Add a visible page reload control and pull-down-to-refresh to AZKTEK WebView."""
from pathlib import Path
import sys

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
source = root / "app/src/main/java/com/azktek/browser/MainActivity.kt"
text = source.read_text(encoding="utf-8")

# Add pull-to-refresh after WebView initialization and before it is attached to the UI.
if "AZTEK_PULL_TO_REFRESH" not in text:
    touch = '''        // AZTEK_PULL_TO_REFRESH: reload when the user pulls down from the top of a page.
        var refreshStartY = 0f
        web.setOnTouchListener { _, event ->
            when (event.actionMasked) {
                MotionEvent.ACTION_DOWN -> refreshStartY = event.y
                MotionEvent.ACTION_UP -> {
                    val distance = event.y - refreshStartY
                    if (web.scrollY <= 0 && distance > dp(96) &&
                        !web.url.isNullOrBlank() && web.url != "about:blank") {
                        status.text = "Refreshing…"
                        web.reload()
                    }
                }
            }
            false
        }
'''
    marker = "        root.addView(web, LinearLayout.LayoutParams(-1, 0, 1f))\n"
    if marker not in text:
        raise SystemExit("Could not find WebView insertion point")
    text = text.replace(marker, touch + marker, 1)

# Add a dedicated reload icon alongside the existing voice control.
if "AZTEK_RELOAD_BUTTON" not in text:
    mic_marker = '''        searchGlow.addView(TextView(this).apply {
            text = "🎙"
'''
    if mic_marker not in text:
        raise SystemExit("Could not find the search-bar microphone control")
    reload_button = '''        // AZTEK_RELOAD_BUTTON: explicit page refresh control in the address bar.
        searchGlow.addView(TextView(this).apply {
            text = "↻"
            textSize = 25f
            gravity = Gravity.CENTER
            setTextColor(Color.rgb(190, 155, 55))
            contentDescription = "Reload webpage"
            isClickable = true
            isFocusable = true
            setOnClickListener {
                animateTap(this)
                val currentUrl = web.url
                if (!currentUrl.isNullOrBlank() && currentUrl != "about:blank") {
                    status.text = "Refreshing…"
                    web.reload()
                } else {
                    Toast.makeText(this@MainActivity, "No webpage to refresh", Toast.LENGTH_SHORT).show()
                }
            }
        }, FrameLayout.LayoutParams(dp(38), -1, Gravity.END or Gravity.CENTER_VERTICAL).apply {
            rightMargin = dp(40)
        })
'''
    text = text.replace(mic_marker, reload_button + mic_marker, 1)

source.write_text(text, encoding="utf-8")
print("Added webpage reload button and pull-down-to-refresh")
