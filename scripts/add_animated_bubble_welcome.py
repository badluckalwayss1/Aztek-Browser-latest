#!/usr/bin/env python3
"""Add a lightweight animated glass-bubble backdrop to first-run welcome/terms screens."""
from pathlib import Path
import sys
import math
import random
import struct
import wave

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
path = root / "app/src/main/java/com/azktek/browser/WelcomeActivity.kt"
if not path.exists():
    raise SystemExit(f"WelcomeActivity not found: {path}")
s = path.read_text(encoding="utf-8")

# Synthesize a short, original cinematic blast effect (low boom + sharp noisy crack).
raw_dir = root / "app/src/main/res/raw"
raw_dir.mkdir(parents=True, exist_ok=True)
blast_path = raw_dir / "bubble_blast.wav"
sample_rate = 22050
duration = 0.62
rng = random.Random(240619)
frames = bytearray()
for n in range(int(sample_rate * duration)):
    t = n / sample_rate
    decay = math.exp(-t * 7.0)
    thump_env = math.exp(-t * 15.0)
    sweep_hz = 105.0 - 68.0 * min(t / duration, 1.0)
    phase = 2.0 * math.pi * sweep_hz * t
    low_boom = math.sin(phase) * thump_env * 0.82
    crack = rng.uniform(-1.0, 1.0) * decay * (0.48 if t < 0.22 else 0.22)
    rumble = math.sin(2.0 * math.pi * 43.0 * t) * decay * 0.22
    sample = max(-1.0, min(1.0, low_boom + crack + rumble))
    frames.extend(struct.pack("<h", int(sample * 26000)))
with wave.open(str(blast_path), "wb") as audio:
    audio.setnchannels(1)
    audio.setsampwidth(2)
    audio.setframerate(sample_rate)
    audio.writeframes(frames)
if "class BubbleBackgroundView" in s:
    print("Animated bubble backdrop already installed.")
    raise SystemExit(0)

s = s.replace(
    "import android.graphics.Color\n",
    "import android.graphics.Color\nimport android.graphics.Canvas\nimport android.graphics.Paint\nimport android.graphics.RadialGradient\nimport android.graphics.Shader\nimport android.os.SystemClock\nimport android.view.MotionEvent\nimport android.media.MediaPlayer\n"
)
s = s.replace(
    "        val scroll = ScrollView(this).apply {\n",
    "        val scroll = ScrollView(this).apply {\n"
)
# Keep the existing edge-to-edge inset listener, but make its surface transparent.
old_bg = """            setBackground(
                GradientDrawable(
                    GradientDrawable.Orientation.TL_BR,
                    intArrayOf(Color.rgb(12, 14, 24), Color.rgb(40, 20, 42), Color.rgb(12, 24, 39))
                )
            )
"""
s = s.replace(old_bg, "            setBackgroundColor(Color.TRANSPARENT)\n")
old_page = """            background = GradientDrawable(
                GradientDrawable.Orientation.TL_BR,
                intArrayOf(Color.rgb(12, 14, 24), Color.rgb(40, 20, 42), Color.rgb(12, 24, 39))
            )
"""
s = s.replace(old_page, "            setBackgroundColor(Color.TRANSPARENT)\n")
s = s.replace(
    "        scroll.addView(page, FrameLayout.LayoutParams(-1, -2))\n        setContentView(scroll)\n",
    """        scroll.addView(page, FrameLayout.LayoutParams(-1, -2))
        val stage = FrameLayout(this).apply {
            setBackground(
                GradientDrawable(
                    GradientDrawable.Orientation.TL_BR,
                    intArrayOf(Color.rgb(7, 10, 24), Color.rgb(35, 13, 43), Color.rgb(8, 25, 42))
                )
            )
            val bubbleLayer = BubbleBackgroundView(this@WelcomeActivity)
            addView(bubbleLayer, FrameLayout.LayoutParams(-1, -1))
            addView(scroll, FrameLayout.LayoutParams(-1, -1))
            scroll.setOnTouchListener { _, event -> bubbleLayer.onTouchEvent(event); false }
        }
        setContentView(stage)
"""
)
# The terms and welcome page should stay readable over the animated background.
s += r'''

/** Canvas-based ambient bubbles: no bitmaps, network calls, or extra dependencies. */
private class BubbleBackgroundView(context: android.content.Context) : View(context) {
    private data class Bubble(
        val x: Float, val radius: Float, val speed: Float,
        val phase: Float, val hue: Int, val drift: Float
    )

    private val paint = Paint(Paint.ANTI_ALIAS_FLAG)
    private val bubbles = List( thirty ) { i ->
        val r = java.util.Random(731L + i * 97L)
        Bubble(
            x = 0.04f + r.nextFloat() * 0.92f,
            radius = 13f + r.nextFloat() * 43f,
            speed = 0.018f + r.nextFloat() * 0.045f,
            phase = r.nextFloat(),
            hue = intArrayOf(0xFF77DDF5.toInt(), 0xFFFF8CCB.toInt(), 0xFFFFD58A.toInt(), 0xFFB79BFF.toInt())[i % 4],
            drift = (r.nextFloat() - 0.5f) * 0.075f
        )
    }
    private var startedAt = 0L
    private val poppedAt = mutableMapOf<Int, Long>()

    override fun onAttachedToWindow() {
        super.onAttachedToWindow()
        startedAt = SystemClock.uptimeMillis()
        postInvalidateOnAnimation()
    }

    override fun onDraw(canvas: Canvas) {
        super.onDraw(canvas)
        if (width <= 0 || height <= 0) return
        val t = (SystemClock.uptimeMillis() - startedAt) / 1000f
        val w = width.toFloat()
        val h = height.toFloat()
        poppedAt.entries.removeAll { now -> SystemClock.uptimeMillis() - now.value > 480L }
        poppedAt.forEach { (index, popped) ->
            val age = (SystemClock.uptimeMillis() - popped).toFloat() / 480f
            if (age < 1f) {
                val b = bubbles[index]
                val cycle = (b.phase + t * b.speed) % 1.25f
                val by = h * (1.12f - cycle)
                val bx = w * (b.x + kotlin.math.sin(t * 0.24f + index) * b.drift)
                for (particle in 0 until 12) {
                    val angle = particle * (Math.PI.toFloat() / 6f)
                    val distance = (radiusFor(b, resources.displayMetrics.density) * (0.35f + age * 1.8f))
                    paint.style = Paint.Style.FILL
                    paint.color = (b.hue and 0x00FFFFFF) or (((1f - age) * 190f).toInt().coerceIn(0, 190) shl 24)
                    canvas.drawCircle(bx + kotlin.math.cos(angle) * distance, by + kotlin.math.sin(angle) * distance, (5f * (1f - age)).coerceAtLeast(0.8f), paint)
                }
            }
        }
        bubbles.forEachIndexed { index, b ->
            if (poppedAt.containsKey(index)) return@forEachIndexed
            val cycle = (b.phase + t * b.speed) % 1.25f
            val y = h * (1.12f - cycle)
            val x = w * (b.x + kotlin.math.sin(t * 0.24f + index) * b.drift)
            val pulse = 0.91f + 0.09f * kotlin.math.sin(t * 1.1f + b.phase * 6.28f)
            val radius = b.radius * resources.displayMetrics.density * pulse
            paint.style = Paint.Style.FILL
            paint.shader = RadialGradient(
                x - radius * 0.28f, y - radius * 0.32f, radius * 1.55f,
                intArrayOf(0x33FFFFFF, (b.hue and 0x00FFFFFF) or 0x22000000, 0x08000000),
                floatArrayOf(0f, 0.58f, 1f), Shader.TileMode.CLAMP
            )
            canvas.drawCircle(x, y, radius, paint)
            paint.shader = null
            paint.style = Paint.Style.STROKE
            paint.strokeWidth = (1.0f + radius * 0.012f).coerceAtMost(2.2f)
            paint.color = (b.hue and 0x00FFFFFF) or 0x66000000
            canvas.drawCircle(x, y, radius, paint)
            paint.color = 0x66FFFFFF
            paint.strokeWidth = (radius * 0.055f).coerceAtLeast(1.2f)
            canvas.drawArc(x - radius * 0.69f, y - radius * 0.69f, x + radius * 0.69f, y + radius * 0.69f,
                205f, 62f, false, paint)
            paint.style = Paint.Style.FILL
            paint.color = 0x88FFFFFF.toInt()
            canvas.drawCircle(x - radius * 0.38f, y - radius * 0.42f, (radius * 0.07f).coerceAtLeast(1.4f), paint)
        }
        paint.shader = null
        postInvalidateOnAnimation()
    }

    private fun radiusFor(b: Bubble, density: Float): Float = b.radius * density

    override fun onTouchEvent(event: MotionEvent): Boolean {
        if (event.action != MotionEvent.ACTION_DOWN) return true
        val now = SystemClock.uptimeMillis()
        val t = (now - startedAt) / 1000f
        val w = width.toFloat()
        val h = height.toFloat()
        bubbles.forEachIndexed { index, b ->
            if (poppedAt.containsKey(index)) return@forEachIndexed
            val cycle = (b.phase + t * b.speed) % 1.25f
            val y = h * (1.12f - cycle)
            val x = w * (b.x + kotlin.math.sin(t * 0.24f + index) * b.drift)
            val pulse = 0.91f + 0.09f * kotlin.math.sin(t * 1.1f + b.phase * 6.28f)
            val radius = b.radius * resources.displayMetrics.density * pulse
            val dx = event.x - x
            val dy = event.y - y
            if (dx * dx + dy * dy <= radius * radius) {
                poppedAt[index] = now
                MediaPlayer.create(context, R.raw.bubble_blast)?.apply {
                    setOnCompletionListener { it.release() }
                    start()
                }
                invalidate()
                return true
            }
        }
        return true
    }

    override fun onDetachedFromWindow() {
        super.onDetachedFromWindow()
    }
}
'''.replace("List( thirty )", "List(30)")
path.write_text(s, encoding="utf-8")
print("Installed animated glass-bubble welcome backdrop.")
