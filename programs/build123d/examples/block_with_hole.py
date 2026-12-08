"""Duman testi parçası: 40 x 30 x 10 mm blok, ortasında Ø8 delik (boydan boya).

Çalıştır:  python programs/build123d/examples/block_with_hole.py
Çıktı:     out/block_with_hole.step  (out/ klasörü .gitignore içinde)
Beklenen:  hacim 12000 - pi * 4^2 * 10 = 11497.3452 mm3, kutu 40 x 30 x 10 mm, geçerli.
"""
import math
import sys
from pathlib import Path

from build123d import Box, Cylinder, export_step

# Windows konsolu cp1252 olabilir: Türkçe harfler için UTF-8'e geç
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# Parametreler (mm)
L, W, H = 40.0, 30.0, 10.0
HOLE_D = 8.0

# Blok merkezde durur: X -20..20, Y -15..15, Z -5..5
part = Box(L, W, H) - Cylinder(HOLE_D / 2, H)

expected = L * W * H - math.pi * (HOLE_D / 2) ** 2 * H
bb = part.bounding_box()
print(f"hacim    : {part.volume:.4f} mm3 (beklenen {expected:.4f})")
print(f"kutu     : {bb.size.X:.3f} x {bb.size.Y:.3f} x {bb.size.Z:.3f} mm")
print(f"geçerli  : {part.is_valid}")
print(f"katı sayı: {len(part.solids())}")

out = Path("out")
out.mkdir(exist_ok=True)
export_step(part, str(out / "block_with_hole.step"))
print(f"STEP     : {out / 'block_with_hole.step'}")
