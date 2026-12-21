#!/usr/bin/env python3
"""Apply matte slate #5E6472 to app utility pages and popup surfaces."""
from pathlib import Path
import re, sys
root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
files = list(root.glob("**/*.kt"))
if not files:
    raise SystemExit("No Kotlin files found")
color = "Color.rgb(94, 100, 114)"
changed = []
for p in files:
    s = p.read_text(encoding="utf-8")
    old = s
    # Set native dialog/popup window backgrounds to matte slate.
    s = re.sub(r"(setBackgroundDrawable\(\s*)ColorDrawable\([^)]*\)(\s*\))",
               lambda m: m.group(1) + "ColorDrawable(" + color + ")" + m.group(2), s)
    # Set explicitly assigned utility/popup surface backgrounds to matte slate.
    s = re.sub(r"(\.setBackgroundColor\(\s*)(?:Color\.[A-Za-z]+|Color\.rgb\([^)]*\)|Color\.parseColor\([^)]*\))(\s*\))",
               lambda m: m.group(1) + color + m.group(2), s)
    s = re.sub(r"(GradientDrawable\(\)\.apply\s*\{\s*setColor\()\s*(?:Color\.[A-Za-z]+|Color\.rgb\([^)]*\)|Color\.parseColor\([^)]*\))",
               lambda m: m.group(1) + color, s)
    if s != old:
        p.write_text(s, encoding="utf-8")
        changed.append(str(p.relative_to(root)))
if not changed:
    raise SystemExit("No matching popup/page background setters found; stopping instead of producing an unchanged APK")
print("Matte slate #5E6472 applied to: " + ", ".join(changed))
