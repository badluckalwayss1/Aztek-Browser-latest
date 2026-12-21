#!/usr/bin/env python3
"""Apply a soft lavender-to-purple gradient only to the Recent Tabs screen."""
from pathlib import Path
import re
import sys

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
matches = list(root.glob("**/app/src/main/java/com/azktek/browser/MainActivity.kt"))
if len(matches) != 1:
    raise SystemExit(f"Expected one MainActivity.kt, found {len(matches)}")
path = matches[0]
source = path.read_text(encoding="utf-8")
start = source.find("    private fun showTabs() {")
end = source.find("    private fun showWorkspacePicker() {", start)
if start < 0 or end < 0:
    raise SystemExit("Could not locate Recent Tabs screen method")
method = source[start:end]

# Replace the colors in the root screen's GradientDrawable, whatever its current palette.
gradient = re.compile(
    r"(background\s*=\s*GradientDrawable\(\s*"
    r"GradientDrawable\.Orientation\.[A-Z_]+\s*,\s*intArrayOf\()"
    r"[\s\S]*?(\)\s*\))",
    re.MULTILINE
)
method, count = gradient.subn(
    r"\g<1>Color.rgb(246, 240, 255), Color.rgb(218, 196, 250), Color.rgb(166, 126, 224)\g<2>",
    method,
    count=1
)
if count != 1:
    raise SystemExit("Could not find the Recent Tabs screen's root gradient drawable")

# The source has nested Color.rgb(...) calls inside intArrayOf(...). The
# broad match above can leave the GradientDrawable closing parenthesis duplicated.
method, fixed = re.subn(
    r"(Color\\.rgb\\(166,\\s*126,\\s*224\\))\\n\\s*\\)\\n(\\s*\\))",
    r"\\1)\\n\\2",
    method,
    count=1
)
if fixed != 1:
    raise SystemExit("Could not normalize the Recent Tabs gradient closing parentheses")

# If the bottom bar uses the known opaque dark fill, make it transparent so the
# lavender gradient remains visible behind the bottom controls. Do not fail if
# this particular source revision styles the bar differently.
method = re.sub(
    r"setBackgroundColor\(Color\.rgb\(20,\s*20,\s*21\)\)",
    "setBackgroundColor(Color.TRANSPARENT)",
    method,
    count=1
)
source = source[:start] + method + source[end:]
path.write_text(source, encoding="utf-8")
print("Applied lavender-purple gradient to Recent Tabs background only.")
