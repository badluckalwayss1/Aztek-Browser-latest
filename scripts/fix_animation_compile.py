from pathlib import Path
import sys

root = Path(sys.argv[1])
matches = list(root.glob("app/src/main/java/com/azktek/browser/MainActivity.kt"))
if len(matches) != 1:
    raise SystemExit(f"Expected one MainActivity.kt, found {len(matches)}")

path = matches[0]
source = path.read_text(encoding="utf-8")
replacements = {
    "searchGlow.setOnClickListener { animateTap(this); showSearchOverlay() }":
        "searchGlow.setOnClickListener { animateTap(searchGlow); showSearchOverlay() }",
    "override fun onDraw(canvas) {":
        "override fun onDraw(canvas: android.graphics.Canvas) {",
}
for old, new in replacements.items():
    count = source.count(old)
    if count > 1:
        raise SystemExit(f"Expected at most one occurrence of {old!r}, found {count}")
    if count == 1:
        source = source.replace(old, new, 1)
    elif new not in source:
        raise SystemExit(f"Neither old nor fixed form found for {old!r}")
path.write_text(source, encoding="utf-8")
print(f"Applied idempotent Kotlin compile fixes to {path}")
