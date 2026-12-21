#!/usr/bin/env python3
"""Scale the home search-bar microphone down to plus-icon visual size."""
from pathlib import Path
import sys

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
path = root / "app/src/main/java/com/azktek/browser/MainActivity.kt"
source = path.read_text(encoding="utf-8")

old = "canvas.scale(0.78f, 0.78f, cx, cy)"
new = "canvas.scale(0.38f, 0.38f, cx, cy)"
if "AZTEK_HOME_MIC_PLUS_MATCH" in source:
    print("Home search microphone already scaled to plus-icon size.")
    raise SystemExit(0)
if source.count(old) != 1:
    raise SystemExit(f"Expected one home search microphone scale; found {source.count(old)}")

source = source.replace(old, new, 1)
anchor = "canvas.scale(0.38f, 0.38f, cx, cy)"
source = source.replace(anchor, anchor + " // AZTEK_HOME_MIC_PLUS_MATCH", 1)
path.write_text(source, encoding="utf-8")
print("Reduced the HOME search-bar microphone drawing to 0.38 scale; tap area and position remain unchanged.")
