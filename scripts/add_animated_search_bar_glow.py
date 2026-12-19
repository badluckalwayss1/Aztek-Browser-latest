#!/usr/bin/env python3
"""Add a clean animated rainbow outline to the home search field and slightly narrow it."""
from pathlib import Path
import sys

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
path = root / "app/src/main/java/com/azktek/browser/MainActivity.kt"
if not path.exists():
    raise SystemExit(f"MainActivity not found: {path}")
s = path.read_text(encoding="utf-8")
if "AZTEK_RAINBOW_SEARCH_BORDER" in s:
    print("Rainbow search border already installed.")
    raise SystemExit(0)

old = """        val searchGlow = FrameLayout(this).apply {
            background = GradientDrawable(
                GradientDrawable.Orientation.LEFT_RIGHT,
                intArrayOf(Color.rgb(255, 76, 105), Color.rgb(151, 72, 255))
            ).apply { cornerRadius = dp(42).toFloat() }
            elevation = dp(12).toFloat()
            setPadding(dp(2), dp(2), dp(2), dp(2))
        }
"""
new = """        // AZTEK_RAINBOW_SEARCH_BORDER: clean container; no red glow or shadow.
        val searchGlow = FrameLayout(this).apply {
            setBackgroundColor(Color.TRANSPARENT)
            elevation = dp(4).toFloat()
            clipChildren = false
            clipToPadding = false
            setPadding(dp(2), dp(2), dp(2), dp(2))
        }
"""
if old not in s:
    raise SystemExit("Could not find the original search bar container; no changes made.")
s = s.replace(old, new, 1)

address_line = "        searchGlow.addView(address, FrameLayout.LayoutParams(-1, -1))"
if address_line not in s:
    raise SystemExit("Could not find the address field insertion point; no changes made.")
s = s.replace(address_line, address_line + """
        // Animated rainbow outline sits directly on the search field, with no halo.
        searchGlow.addView(AztekRainbowSearchBorderView(this@MainActivity),
            FrameLayout.LayoutParams(-1, -1))
""", 1)

# Narrow the complete search control by 24dp and keep it visually centered.
anchor = '        searchGlow.addView(TextView(this).apply { text = "🎙"'
pos = s.find(anchor)
if pos < 0:
    raise SystemExit("Could not find the microphone control to finish the search-bar layout patch.")
end = s.find("\n", s.find("})", pos))
if end < 0:
    raise SystemExit("Could not locate the end of the microphone control.")
s = s[:end+1] + """
        searchGlow.post {
            val lp = searchGlow.layoutParams
            if (lp != null && searchGlow.width > dp(24)) {
                lp.width = searchGlow.width - dp(24)
                searchGlow.layoutParams = lp
                searchGlow.translationX = dp(12).toFloat()
            }
        }
""" + s[end+1:]

s += r'''

/** Thin, continuously rotating rainbow outline; deliberately no red glow or shadow. */
private class AztekRainbowSearchBorderView(context: android.content.Context) : View(context) {
    private val density = resources.displayMetrics.density
    private val colors = intArrayOf(
        Color.rgb(255, 55, 90),
        Color.rgb(255, 165, 45),
        Color.rgb(255, 235, 65),
        Color.rgb(65, 225, 130),
        Color.rgb(45, 195, 255),
        Color.rgb(95, 105, 255),
        Color.rgb(205, 75, 255),
        Color.rgb(255, 55, 90)
    )
    private var angle = 0f
    private var shader: android.graphics.SweepGradient? = null
    private val matrix = android.graphics.Matrix()
    private val paint = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply {
        style = android.graphics.Paint.Style.STROKE
        strokeWidth = 2.4f * density
    }

    init {
        isClickable = false
        isFocusable = false
        setLayerType(View.LAYER_TYPE_SOFTWARE, null)
        android.animation.ValueAnimator.ofFloat(0f, 360f).apply {
            duration = 4200L
            repeatCount = android.animation.ValueAnimator.INFINITE
            interpolator = android.view.animation.LinearInterpolator()
            addUpdateListener {
                angle = it.animatedValue as Float
                invalidate()
            }
            start()
        }
    }

    override fun onSizeChanged(w: Int, h: Int, oldw: Int, oldh: Int) {
        super.onSizeChanged(w, h, oldw, oldh)
        if (w > 0 && h > 0) {
            shader = android.graphics.SweepGradient(w / 2f, h / 2f, colors, null)
            paint.shader = shader
        }
    }

    override fun onDraw(canvas: android.graphics.Canvas) {
        super.onDraw(canvas)
        if (width <= 0 || height <= 0) return
        val inset = paint.strokeWidth / 2f + 1f * density
        val rect = android.graphics.RectF(
            inset, inset, width - inset, height - inset
        )
        matrix.setRotate(angle, width / 2f, height / 2f)
        shader?.setLocalMatrix(matrix)
        canvas.drawRoundRect(rect, 40f * density, 40f * density, paint)
    }
}
'''
path.write_text(s, encoding="utf-8")
print("Installed thin animated rainbow border; removed all red halo drawing.")
