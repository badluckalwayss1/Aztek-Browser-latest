#!/usr/bin/env python3
"""Reduce only the search-popup microphone glyph while preserving its tap area."""
from pathlib import Path
import sys

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
path = root / "app/src/main/java/com/azktek/browser/MainActivity.kt"
source = path.read_text(encoding="utf-8")

if "AZTEK_POPUP_MIC_SCALED" in source:
    print("Popup microphone already scaled.")
    raise SystemExit(0)

old_glyph = 'text = "🎙"; textSize = 22f; gravity = Gravity.CENTER'
if old_glyph not in source:
    raise SystemExit("Could not find the expected popup microphone glyph; stopping safely.")
source = source.replace(old_glyph, 'text = "🎙"; textSize = 17f; gravity = Gravity.CENTER', 1)

old_size = 'LinearLayout.LayoutParams(dp(48), dp(54))'
if old_size not in source:
    raise SystemExit("Could not find the expected popup microphone touch-area width; stopping safely.")
source = source.replace(old_size, 'LinearLayout.LayoutParams(dp(42), dp(54))', 1)

source = source.replace(
    '        sheet.addView(inputRow)',
    '        // AZTEK_POPUP_MIC_SCALED: smaller glyph, comfortable touch target.\n        sheet.addView(inputRow)',
    1
)
path.write_text(source, encoding="utf-8")
print("Reduced popup microphone glyph to 17sp and narrowed its touch area to 42dp.")
