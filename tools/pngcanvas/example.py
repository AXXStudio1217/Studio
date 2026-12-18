#!/usr/bin/env python3
"""example.py -- draw a small PNG with pngcanvas (no PIL, no deps)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pngcanvas as P

c = P.Canvas(520, 260)
c.text(20, 20, "AXX STUDIO", P.YEL, scale=2)
c.text(20, 46, "PNGCANVAS  EXAMPLE", P.GRAY, scale=1)

c.rect(20, 80, 220, 90, fill=P.FILL, outline=P.BLUE, t=2)
c.text(30, 92, "CANVAS", P.TXT, scale=2)
c.text(30, 122, "Zlib + struct", P.GRAY, scale=1)

c.rect(280, 80, 220, 90, fill=P.FILL, outline=P.YEL, t=2)
c.text(290, 92, "5X7 FONT", P.TXT, scale=2)
c.text(290, 122, "ASCII ONLY", P.GRAY, scale=1)

c.arrow(240, 125, 276, 125, P.EDGE, 2)
c.text(20, 200, "1200 X 600? NO: 520 X 260", P.GREEN, scale=1)

out = Path(__file__).resolve().parent / "example.png"
c.save(out)
print("wrote", out, out.stat().st_size, "bytes")
