#!/usr/bin/env python3
"""Upgrade the centered loader to a designed continuously rotating refresh glyph."""
from pathlib import Path
import re, sys

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
source = root / "app/src/main/java/com/azktek/browser/MainActivity.kt"
code = source.read_text(encoding="utf-8")

if "AZTEK_ANIMATED_REFRESH_GLYPH" not in code:
    # Replace the plain system spinner with a styled circular refresh-arrow badge.
    pattern = re.compile(
        r'        val pageLoadingIndicator = android\.widget\.ProgressBar\([\s\S]*?'
        r'        pageFrame\.addView\([\s\S]*?\n        \)\n',
        re.MULTILINE
    )
    replacement = """        // AZTEK_ANIMATED_REFRESH_GLYPH: branded rotating refresh indicator.
        val pageLoadingIndicator = TextView(this).apply {
            text = "⟳"
            textSize = 43f
            gravity = Gravity.CENTER
            setTextColor(Color.rgb(244, 190, 105))
            background = android.graphics.drawable.GradientDrawable().apply {
                shape = android.graphics.drawable.GradientDrawable.OVAL
                setColor(Color.argb(205, 28, 28, 34))
                setStroke(dp(2), Color.rgb(230, 135, 160))
            }
            elevation = dp(8).toFloat()
            visibility = View.GONE
            contentDescription = "Refreshing webpage"
        }
        val pageRefreshRotation = android.animation.ObjectAnimator.ofFloat(
            pageLoadingIndicator, View.ROTATION, 0f, 360f
        ).apply {
            duration = 850L
            repeatCount = android.animation.ValueAnimator.INFINITE
            interpolator = android.view.animation.LinearInterpolator()
        }
        pageFrame.addView(
            pageLoadingIndicator,
            FrameLayout.LayoutParams(dp(54), dp(54), Gravity.CENTER)
        )
"""
    code, count = pattern.subn(replacement, code, count=1)
    if count != 1:
        raise SystemExit("Could not find the existing centered page loader to upgrade")

    # Start and stop rotation with the WebView's actual loading lifecycle.
    code = code.replace(
        "pageLoadingIndicator.visibility = View.VISIBLE",
        "pageLoadingIndicator.visibility = View.VISIBLE\n                pageRefreshRotation.start()"
    )
    code = code.replace(
        "pageLoadingIndicator.visibility = View.GONE",
        "pageRefreshRotation.cancel()\n                pageLoadingIndicator.rotation = 0f\n                pageLoadingIndicator.visibility = View.GONE"
    )
    source.write_text(code, encoding="utf-8")
    print("Upgraded to a continuously rotating designed refresh indicator.")
else:
    print("Animated refresh glyph already installed.")
