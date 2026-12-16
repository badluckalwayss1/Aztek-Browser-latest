#!/usr/bin/env python3
"""Replace the refresh glyph with a neon red-pink-orange gradient glowing circular arrow."""
from pathlib import Path
import re, sys

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
source = root / "app/src/main/java/com/azktek/browser/MainActivity.kt"
code = source.read_text(encoding="utf-8")

if "AZTEK_NEON_GRADIENT_REFRESH" in code:
    print("Neon gradient refresh indicator already installed.")
    raise SystemExit(0)

start = code.find("        // AZTEK_ANIMATED_REFRESH_GLYPH:")
end_marker = "        pageFrame.addView(\n            pageLoadingIndicator,"
end = code.find(end_marker, start)
if start < 0 or end < 0:
    raise SystemExit("Could not find the existing animated refresh glyph")

replacement = """        // AZTEK_NEON_GRADIENT_REFRESH: glowing red-to-pink gradient refresh arrow.
        val pageLoadingIndicator = object : View(this) {
            private val ringPaint = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply {
                style = android.graphics.Paint.Style.STROKE
                strokeWidth = dp(4).toFloat()
                strokeCap = android.graphics.Paint.Cap.ROUND
                strokeJoin = android.graphics.Paint.Join.ROUND
            }
            private val arrowPaint = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply {
                style = android.graphics.Paint.Style.STROKE
                strokeWidth = dp(4).toFloat()
                strokeCap = android.graphics.Paint.Cap.ROUND
                strokeJoin = android.graphics.Paint.Join.ROUND
            }
            override fun onDraw(canvas: android.graphics.Canvas) {
                super.onDraw(canvas)
                val cx = width / 2f
                val cy = height / 2f
                val radius = (minOf(width, height) / 2f) - dp(9)
                val colors = intArrayOf(
                    Color.rgb(255, 45, 75),
                    Color.rgb(255, 35, 145),
                    Color.rgb(190, 65, 255),
                    Color.rgb(255, 75, 105)
                )
                val shader = android.graphics.SweepGradient(cx, cy, colors, null)
                ringPaint.shader = shader
                ringPaint.setShadowLayer(dp(9).toFloat(), 0f, 0f, Color.rgb(255, 45, 115))
                arrowPaint.shader = shader
                arrowPaint.setShadowLayer(dp(10).toFloat(), 0f, 0f, Color.rgb(255, 45, 115))
                setLayerType(View.LAYER_TYPE_SOFTWARE, null)

                val bounds = android.graphics.RectF(cx - radius, cy - radius, cx + radius, cy + radius)
                canvas.drawArc(bounds, -48f, 292f, false, ringPaint)

                val head = android.graphics.Path().apply {
                    moveTo(cx + radius * 0.70f, cy - radius * 0.72f)
                    lineTo(cx + radius * 0.99f, cy - radius * 0.72f)
                    lineTo(cx + radius * 0.96f, cy - radius * 0.42f)
                }
                canvas.drawPath(head, arrowPaint)
                ringPaint.clearShadowLayer()
                arrowPaint.clearShadowLayer()
            }
        }.apply {
            visibility = View.GONE
            contentDescription = "Refreshing webpage"
        }
        val pageRefreshRotation = android.animation.ObjectAnimator.ofFloat(
            pageLoadingIndicator, View.ROTATION, 0f, 360f
        ).apply {
            duration = 900L
            repeatCount = android.animation.ValueAnimator.INFINITE
            interpolator = android.view.animation.LinearInterpolator()
        }
"""
code = code[:start] + replacement + code[end:]
source.write_text(code, encoding="utf-8")
print("Installed neon gradient glowing circular refresh arrow.")
