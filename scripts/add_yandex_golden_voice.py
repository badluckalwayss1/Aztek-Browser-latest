from pathlib import Path
import sys

root = Path(sys.argv[1])
path = root / "app/src/main/java/com/azktek/browser/MainActivity.kt"
source = path.read_text(encoding="utf-8")

old = '''        searchGlow.addView(TextView(this).apply {
            text = "🎙"
            textSize = 19f
            gravity = Gravity.CENTER
            setTextColor(Color.rgb(85, 85, 90))
            setOnClickListener { animateTap(this); voiceSearch() }
        }, FrameLayout.LayoutParams(dp(42), -1, Gravity.END or Gravity.CENTER_VERTICAL))'''

new = '''        val yandexVoiceIcon = object : View(this) {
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
                canvas.scale(0.38f, 0.38f, cx, cy) // Match plus icon visual size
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
            setOnClickListener {
                animateTap(this)
                voiceSearch()
            }
        }
        searchGlow.addView(
            yandexVoiceIcon,
            FrameLayout.LayoutParams(dp(36), -1, Gravity.END or Gravity.CENTER_VERTICAL)
        )'''

if source.count(old) != 1:
    raise SystemExit(f"Expected one old microphone block; found {source.count(old)}")
source = source.replace(old, new, 1)
source = source.replace(
    'searchGlow.setOnClickListener { animateTap(this); showSearchOverlay() }',
    'searchGlow.setOnClickListener { animateTap(searchGlow); showSearchOverlay() }',
    1
)
path.write_text(source, encoding="utf-8")
print("Installed golden Yandex microphone with existing voiceSearch() action.")
