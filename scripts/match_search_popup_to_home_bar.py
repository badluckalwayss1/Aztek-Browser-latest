#!/usr/bin/env python3
from pathlib import Path
import sys

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
path = root / "app/src/main/java/com/azktek/browser/MainActivity.kt"
s = path.read_text(encoding="utf-8")

if "AZTEK_POPUP_HOME_SEARCH_STYLE" in s:
    print("Popup search bar already matches the home style.")
    raise SystemExit(0)

old_bg = """            background = GradientDrawable().apply {
                setColor(Color.rgb(48, 48, 50))
                cornerRadius = dp(32).toFloat()
                setStroke(dp(1), Color.rgb(78, 78, 82))
            }"""
new_bg = """            // AZTEK_POPUP_HOME_SEARCH_STYLE: match the home bar's rounded white field.
            background = GradientDrawable().apply {
                setColor(Color.WHITE)
                cornerRadius = dp(40).toFloat()
            }"""
if old_bg not in s:
    raise SystemExit("Could not locate popup search-bar background.")
s = s.replace(old_bg, new_bg, 1)

s = s.replace(
    'setHintTextColor(Color.rgb(155, 155, 160))\n            setTextColor(Color.WHITE); textSize = 16f',
    'setHintTextColor(Color.rgb(145, 145, 150))\n            setTextColor(Color.BLACK); textSize = 15f', 1
)

old_voice = """        inputRow.addView(TextView(this).apply {
            text = "🎙"; textSize = 22f; gravity = Gravity.CENTER
            setTextColor(Color.WHITE); setOnClickListener { voiceSearch() }
        }, LinearLayout.LayoutParams(dp(48), dp(54)))"""
new_voice = """        // Same custom golden Yandex microphone used by the home search bar.
        val popupYandexVoiceIcon = object : View(this) {
            private val micPaint = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply {
                color = Color.rgb(198, 145, 25)
                style = android.graphics.Paint.Style.STROKE
                strokeWidth = dp(2).toFloat()
                strokeCap = android.graphics.Paint.Cap.ROUND
                strokeJoin = android.graphics.Paint.Join.ROUND
            }
            private val haloPaint = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply {
                color = Color.argb(32, 218, 166, 42)
                style = android.graphics.Paint.Style.FILL
            }
            override fun onDraw(canvas: Canvas) {
                super.onDraw(canvas)
                val cx = width / 2f
                val cy = height / 2f
                val unit = dp(1).toFloat()
                canvas.save()
                canvas.scale(0.78f, 0.78f, cx, cy)
                canvas.drawCircle(cx, cy, 17f * unit, haloPaint)
                canvas.drawRoundRect(
                    cx - 5f * unit, cy - 12f * unit,
                    cx + 5f * unit, cy + 5f * unit,
                    5f * unit, 5f * unit, micPaint
                )
                canvas.drawArc(
                    cx - 10f * unit, cy - 8f * unit,
                    cx + 10f * unit, cy + 12f * unit,
                    0f, 180f, false, micPaint
                )
                canvas.drawLine(cx, cy + 12f * unit, cx, cy + 17f * unit, micPaint)
                canvas.drawLine(cx - 6f * unit, cy + 17f * unit, cx + 6f * unit, cy + 17f * unit, micPaint)
                canvas.restore()
            }
        }.apply {
            contentDescription = "Yandex-style voice search"
            isClickable = true
            isFocusable = true
            setOnClickListener { animateTap(this); voiceSearch() }
        }
        inputRow.addView(popupYandexVoiceIcon, LinearLayout.LayoutParams(dp(36), dp(58)))"""
if old_voice not in s:
    raise SystemExit("Could not locate popup microphone.")
s = s.replace(old_voice, new_voice, 1)
s = s.replace(
    'inputRow.addView(field, LinearLayout.LayoutParams(0, dp(54), 1f))',
    'inputRow.addView(field, LinearLayout.LayoutParams(0, dp(58), 1f))', 1
)
s = s.replace(
    '}, LinearLayout.LayoutParams(dp(48), dp(54)))\n        val field = EditText(this).apply {',
    '}, LinearLayout.LayoutParams(dp(42), dp(58)))\n        val field = EditText(this).apply {', 1
)
path.write_text(s, encoding="utf-8")
print("Popup search bar and voice icon updated.")
