#!/usr/bin/env python3
"""Add a continuously animated spectrum edge and radiant red glow to the home search bar."""
from pathlib import Path
import sys

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
path = root / "app/src/main/java/com/azktek/browser/MainActivity.kt"
if not path.exists():
    raise SystemExit(f"MainActivity not found: {path}")
s = path.read_text(encoding="utf-8")
if "AZTEK_ANIMATED_SEARCH_GLOW" in s:
    print("Animated search-bar glow already installed.")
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
new = """        // AZTEK_ANIMATED_SEARCH_GLOW: rotating spectrum rim with a radiant red halo.
        val searchGlow = FrameLayout(this).apply {
            setBackgroundColor(Color.TRANSPARENT)
            elevation = dp(12).toFloat()
            clipChildren = false
            clipToPadding = false
            setPadding(dp(2), dp(2), dp(2), dp(2))
        }
"""
if old not in s:
    raise SystemExit("Could not find the known home search-bar FrameLayout; no changes made.")
s = s.replace(old, new, 1)
controls = """        searchGlow.addView(TextView(this).apply {
            text = "🎙"
            textSize = 19f
            gravity = Gravity.CENTER
            setTextColor(Color.rgb(85, 85, 90))
            setOnClickListener { animateTap(this); voiceSearch() }
        }, FrameLayout.LayoutParams(dp(42), -1, Gravity.END or Gravity.CENTER_VERTICAL))
"""
if controls not in s:
    raise SystemExit("Could not find the search-bar controls; no changes made.")
s = s.replace(controls, controls + """        // Draw the animated rim above the white address field.
        searchGlow.addView(AztekAnimatedSearchBorderView(this@MainActivity),
            FrameLayout.LayoutParams(-1, -1))
""", 1)
s += r'''

/** Rotating multicolor rim and soft red neon halo for the home search field. */
private class AztekAnimatedSearchBorderView(context: android.content.Context) : View(context) {
    private val density = resources.displayMetrics.density
    private val matrix = android.graphics.Matrix()
    private val spectrum = android.graphics.SweepGradient(
        0f, 0f,
        intArrayOf(
            Color.rgb(255, 30, 55), Color.rgb(255, 45, 165),
            Color.rgb(125, 75, 255), Color.rgb(40, 205, 255),
            Color.rgb(255, 205, 55), Color.rgb(255, 30, 55)
        ), null
    )
    private val halo = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply {
        style = android.graphics.Paint.Style.STROKE
        strokeWidth = 4.2f * density
        color = Color.rgb(255, 25, 55)
    }
    private val rim = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply {
        style = android.graphics.Paint.Style.STROKE
        strokeWidth = 2.8f * density
        shader = spectrum
    }
    private var angle = 0f
    private var pulse = 0.7f

    init {
        setLayerType(View.LAYER_TYPE_SOFTWARE, null)
        android.animation.ValueAnimator.ofFloat(0f, 360f).apply {
            duration = 5200L
            repeatCount = android.animation.ValueAnimator.INFINITE
            interpolator = android.view.animation.LinearInterpolator()
            addUpdateListener {
                angle = it.animatedValue as Float
                invalidate()
            }
            start()
        }
        android.animation.ValueAnimator.ofFloat(0.48f, 1f).apply {
            duration = 1250L
            repeatMode = android.animation.ValueAnimator.REVERSE
            repeatCount = android.animation.ValueAnimator.INFINITE
            interpolator = android.view.animation.AccelerateDecelerateInterpolator()
            addUpdateListener {
                pulse = it.animatedValue as Float
                invalidate()
            }
            start()
        }
    }

    override fun onDraw(canvas: android.graphics.Canvas) {
        super.onDraw(canvas)
        if (width <= 0 || height <= 0) return
        val inset = 2.2f * density
        val rect = android.graphics.RectF(inset, inset, width - inset, height - inset)
        val radius = 40f * density
        halo.alpha = (95 + pulse * 125).toInt().coerceIn(0, 220)
        halo.setShadowLayer((8f + pulse * 11f) * density, 0f, 0f, Color.rgb(255, 20, 55))
        canvas.drawRoundRect(rect, radius, radius, halo)
        matrix.setRotate(angle, width / 2f, height / 2f)
        spectrum.setLocalMatrix(matrix)
        rim.setShadowLayer(5f * density, 0f, 0f, Color.rgb(255, 35, 100))
        canvas.drawRoundRect(rect, radius, radius, rim)
        halo.clearShadowLayer()
        rim.clearShadowLayer()
    }
}
'''
path.write_text(s, encoding="utf-8")
print("Installed animated spectrum border and pulsing red neon halo.")
