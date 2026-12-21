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
    raise SystemExit("Could not locate Recent Tabs screen method; refusing to patch")
method = source[start:end]

# Change only the screen's own background gradient, not webpage colors or tab previews.
pattern = re.compile(
    r"intArrayOf\(\s*Color\.rgb\(18,\s*19,\s*20\),\s*"
    r"Color\.rgb\(27,\s*27,\s*29\),\s*Color\.rgb\(12,\s*13,\s*14\)\s*\)"
)
replacement = "intArrayOf(Color.rgb(246, 240, 255), Color.rgb(218, 196, 250), Color.rgb(166, 126, 224))"
method, count = pattern.subn(replacement, method, count=1)
if count != 1:
    raise SystemExit("Expected original #184 Recent Tabs background gradient was not found")

# Keep the bottom action bar transparent so the gradient continues behind it.
bottom_pattern = re.compile(r"setBackgroundColor\(Color\.rgb\(20,\s*20,\s*21\)\)")
method, bottom_count = bottom_pattern.subn("setBackgroundColor(Color.TRANSPARENT)", method, count=1)
if bottom_count != 1:
    raise SystemExit("Expected Recent Tabs bottom bar background was not found")

source = source[:start] + method + source[end:]
path.write_text(source, encoding="utf-8")
print("Applied lavender-purple gradient to Recent Tabs background only.")
