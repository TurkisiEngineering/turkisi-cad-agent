"""Bir STEP dosyasını build123d ile ölçer: hacim, yüzey alanı, sınır kutusu, katı sayısı, geçerlilik.

Kullanım:
    python measure.py parca.step
    python measure.py parca.step --expect-volume 11497.35 --expect-bbox 40 30 10 --tol 0.01

--expect-* verilirse sonuç karşılaştırılır; tutmazsa çıkış kodu 1 olur.
--tol göreli toleranstır (0.01 = %1). Yalnız build123d gerekir (pip install build123d).
"""
import argparse
import json
import sys

from build123d import import_step


def measure(path: str) -> dict:
    shape = import_step(path)
    solids = shape.solids()
    bb = shape.bounding_box()
    return {
        "file": path,
        "solids": len(solids),
        "valid": bool(shape.is_valid),
        "volume_mm3": round(shape.volume, 4),
        "area_mm2": round(shape.area, 4),
        "bbox_min": [round(v, 4) for v in (bb.min.X, bb.min.Y, bb.min.Z)],
        "bbox_max": [round(v, 4) for v in (bb.max.X, bb.max.Y, bb.max.Z)],
        "bbox_size": [round(v, 4) for v in (bb.size.X, bb.size.Y, bb.size.Z)],
        "faces": len(shape.faces()),
        "edges": len(shape.edges()),
    }


def close(a: float, b: float, tol: float) -> bool:
    return abs(a - b) <= tol * max(abs(b), 1e-9)


def main() -> int:
    # Windows konsolu cp1252 olabilir: Türkçe harfler için UTF-8'e geç
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="STEP dosyasını ölç (build123d).")
    ap.add_argument("step")
    ap.add_argument("--expect-volume", type=float)
    ap.add_argument("--expect-bbox", type=float, nargs=3, metavar=("X", "Y", "Z"))
    ap.add_argument("--tol", type=float, default=0.01)
    args = ap.parse_args()

    r = measure(args.step)
    checks = []
    checks.append(("tek katı", r["solids"] == 1, f"{r['solids']} katı"))
    checks.append(("geçerli (is_valid)", r["valid"], str(r["valid"])))
    if args.expect_volume is not None:
        ok = close(r["volume_mm3"], args.expect_volume, args.tol)
        checks.append(("hacim", ok, f"{r['volume_mm3']} / beklenen {args.expect_volume}"))
    if args.expect_bbox is not None:
        ok = all(close(a, b, args.tol) for a, b in zip(r["bbox_size"], args.expect_bbox))
        checks.append(("kutu", ok, f"{r['bbox_size']} / beklenen {args.expect_bbox}"))
    r["checks"] = [{"name": n, "pass": p, "detail": d} for n, p, d in checks]
    r["pass"] = all(p for _, p, _ in checks)

    print(json.dumps(r, ensure_ascii=False, indent=2))
    return 0 if r["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
