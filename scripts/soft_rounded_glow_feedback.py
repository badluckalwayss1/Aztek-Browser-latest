from pathlib import Path
import re
import sys

root = Path(sys.argv[1])
path = root / "app/src/main/java/com/azktek/browser/MainActivity.kt"
source = path.read_text(encoding="utf-8")

# Replace the existing tap animation with a rounded, low-opacity gold glow.
# Keep the original background so the pressed effect never becomes a persistent yellow tile.
pattern = re.compile(r"(?m)^([ \\t]*)(?:private\\s+)?fun\\s+animateTap\\s*\\(\\s*(\\w+)\\s*:\\s*View\\s*\\)\\s*\\{")
match = pattern.search(source)
if not match:
    if "private fun animateTap(view: View)" in source:
        raise SystemExit("Found animateTap but could not parse its declaration safely")
    raise SystemExit("Could not find animateTap(View); refusing to change unrelated UI code")

start = match.start()
brace = source.find("{", match.start())
depth = 0
end = None
for i in range(brace, len(source)):
    if source[i] == "{":
        depth += 1
    elif source[i] == "}":
        depth -= 1
        if depth == 0:
            end = i + 1
            break
if end is None:
    raise SystemExit("Could not locate the end of animateTap(View)")

indent = match.group(1)
view = match.group(2)
replacement = f'''{indent}private fun animateTap({view}: View) {{
{indent}    val originalBackground = {view}.background
{indent}    val glow = android.graphics.drawable.GradientDrawable().apply {{
{indent}        shape = android.graphics.drawable.GradientDrawable.RECTANGLE
{indent}        cornerRadius = dp(22).toFloat()
{indent}        setColor(Color.argb(34, 218, 165, 32))
{indent}        setStroke(dp(1), Color.argb(72, 230, 185, 75))
{indent}    }}
{indent}    {view}.animate().cancel()
{indent}    {view}.background = glow
{indent}    {view}.animate()
{indent}        .scaleX(0.965f).scaleY(0.965f)
{indent}        .translationZ(dp(3).toFloat())
{indent}        .setDuration(90)
{indent}        .withEndAction {{
{indent}            {view}.animate().scaleX(1f).scaleY(1f)
{indent}                .translationZ(0f).setDuration(190)
{indent}                .setInterpolator(android.view.animation.OvershootInterpolator(1.15f)).start()
{indent}        }}.start()
{indent}    {view}.postDelayed({{
{indent}        if ({view}.background === glow) {view}.background = originalBackground
{indent}    }}, 340)
{indent}}}'''
source = source[:start] + replacement + source[end:]
path.write_text(source, encoding="utf-8")
print("Updated animateTap(View): rounded translucent gold glow and smooth scale animation.")
