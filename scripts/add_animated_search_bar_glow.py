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
address_line = "        searchGlow.addView(address, FrameLayout.LayoutParams(-1, -1))"
if address_line not in s:
    raise SystemExit("Could not find the address field insertion point; no changes made.")
s = s.replace(address_line, address_line + """
        // Draw the animated rim above the white address field; buttons are added above it.
        searchGlow.addView(AztekAnimatedSearchBorderView(this@MainActivity),
            FrameLayout.LayoutParams(
                FrameLayout.LayoutParams.MATCH_PARENT + dp(96),
                FrameLayout.LayoutParams.MATCH_PARENT + dp(56)
            ).apply {
                // Give the drawing canvas real extra dimensions; negative margins alone
                // do not enlarge a View's canvas and Android clips drawing at its bounds.
                leftMargin = -dp(48)
                rightMargin = -dp(48)
                topMargin = -dp(28)
                bottomMargin = -dp(28)
            })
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
        val inset = 48f * density
        val verticalInset = 28f * density
        // Keep the spectrum rim aligned with the white search field while the larger
        // View canvas provides room for the surrounding flame to actually be drawn.
        val rect = android.graphics.RectF(
            inset + 2.2f * density, verticalInset + 2.2f * density,
            width - inset - 2.2f * density, height - verticalInset - 2.2f * density
        )
        val radius = 40f * density
        // Broad layered red light fills the expanded canvas around the search area.
        val flameRect = android.graphics.RectF(
            3f * density, 3f * density,
            width - 3f * density, height - 3f * density
        )
        halo.alpha = (125 + pulse * 120).toInt().coerceIn(0, 245)
        halo.strokeWidth = (13f + pulse * 7f) * density
        halo.setShadowLayer((25f + pulse * 22f) * density, 0f, 0f, Color.rgb(255, 12, 28))
        canvas.drawRoundRect(flameRect, radius + 22f * density, radius + 22f * density, halo)
        halo.alpha = (80 + pulse * 100).toInt().coerceIn(0, 190)
        halo.strokeWidth = 5f * density
        halo.setShadowLayer((13f + pulse * 14f) * density, 0f, 0f, Color.rgb(255, 65, 12))
        canvas.drawRoundRect(rect, radius, radius, halo)
        matrix.setRotate(angle, width / 2f, height / 2f)
        spectrum.setLocalMatrix(matrix)
        rim.setShadowLayer(9f * density, 0f, 0f, Color.rgb(255, 35, 55))
        canvas.drawRoundRect(rect, radius, radius, rim)
        halo.clearShadowLayer()
        rim.clearShadowLayer()
    }
}
'''
path.write_text(s, encoding="utf-8")
print("Installed animated spectrum border and pulsing red neon halo.")
