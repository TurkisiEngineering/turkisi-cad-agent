"""Real build123d regression. A shifted hole must fail only the X-axis check."""
import math
import sys
from pathlib import Path

from build123d import Box, Cylinder, GeomType, Pos

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "skills/cad-verify/scripts"))
import verify_table  # noqa: E402


# The same, fixed expectations apply to both solids. V1 = 40*30*10 - pi*4**2*10.
SPEC = """
| id | özellik | nominal | tolerans | birim | nasıl ölçülür |
|---|---|---|---|---|---|
| V0 | katı sayısı | 1 | 0 | adet | solids |
| V1 | hacim | 11497.3452 | ±0.001 | mm³ | volume |
| V2 | X sınırları | -20..20 | ±0.001 | mm | bounding_box |
| V3 | Y sınırları | -15..15 | ±0.001 | mm | bounding_box |
| V4 | Z sınırları | -5..5 | ±0.001 | mm | bounding_box |
| V5 | geçerlilik | 1 | 0 | adet | is_valid |
| D1 | delik çapı | 8 | ±0.05 | mm | silindir yarıçapı × 2 |
| D2 | delik ekseni X | 0 | ±0.10 | mm | silindir ekseni |
| D3 | delik ekseni Y | 0 | ±0.10 | mm | silindir ekseni |
"""


def measure(part):
    face, = part.faces().filter_by(GeomType.CYLINDER)
    axis = face.axis_of_rotation
    if not math.isclose(abs(axis.direction.Z), 1.0):
        raise ValueError("Delik ekseni Z yönünde olmalı")
    box = part.bounding_box()
    return {
        "V0": len(part.solids()),
        "V1": part.volume,
        "V2": [box.min.X, box.max.X],
        "V3": [box.min.Y, box.max.Y],
        "V4": [box.min.Z, box.max.Z],
        "V5": int(part.is_valid),
        "D1": 2 * face.radius,
        "D2": axis.position.X,
        "D3": axis.position.Y,
    }


def main():
    rows = verify_table.parse_tables(SPEC)
    block = Box(40, 30, 10)
    for offset, expected_failures in [(0, 0), (1, 1)]:
        part = block - Pos(offset, 0, 0) * Cylinder(4, 10)
        if part.volume >= block.volume or len(part.faces()) != len(block.faces()) + 1:
            raise AssertionError("Delik işlemi beklenen hacim ve yüz değişimini vermedi")
        values = measure(part)
        print(f"Hacim {values['V1']:.8f} mm³, eksen X {values['D2']:.3f} mm")
        table, results = verify_table.build(rows, values)
        print(table)
        if results["KALDI"] != expected_failures or results["GEÇTİ"] != len(rows) - expected_failures:
            raise AssertionError(results)
        _, position = verify_table.build([r for r in rows if r["id"] == "D2"], {"D2": values["D2"]})
        if position["KALDI"] != expected_failures:
            raise AssertionError(f"Beklenmeyen eksen kararı {position}")
    print("PASS")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
