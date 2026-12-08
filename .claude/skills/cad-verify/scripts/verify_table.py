#!/usr/bin/env python3
"""Build the verification table of cad-verify from DESIGN_SPEC.md and measured values.

Usage:
    python verify_table.py DESIGN_SPEC.md measured.json [--out VERIFY_R1.md]

DESIGN_SPEC.md: every markdown table whose header has the columns `id`, `tolerans` and
`nominal` (or `beklenen`) is read. Optional columns: `özellik` / `büyüklük`, `birim`,
`nasıl ölçülür`.

measured.json: one key per row id. A value is
    80.003                                   a number
    [-40.001, 40.002]                        a range (nominal written as "a..b")
    {"value": 80.003, "how": "bbox xmax-xmin"}
    {"value": null, "how": "reason it could not be measured"}
A row id missing from measured.json is reported as ÖLÇÜLEMEDİ.

Tolerance formats: ±0.10, +-0.10, +0.10/0, +0.2/-0.1, ±0.5%, 0, belirtilmedi (or empty).
Results: GEÇTİ, KALDI, ÖLÇÜLEMEDİ, AÇIK (no tolerance in the spec).
Exit code: 0 when every row is GEÇTİ, 1 otherwise, 2 on input errors.
Standard library only. This script compares numbers; it never measures anything.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

EPS = 1e-9


def norm(s: str) -> str:
    return s.strip().strip("`").strip().lower()


def num(s):
    s = str(s).strip().strip("`").replace(",", ".").replace(" ", "")
    try:
        return float(s)
    except ValueError:
        return None


def parse_tables(text: str):
    rows = []
    lines = text.replace("\r\n", "\n").split("\n")
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if line.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s:|-]+\|$", lines[i + 1].strip()):
            header = [norm(c) for c in line.strip("|").split("|")]
            has_nom = "nominal" in header or "beklenen" in header
            if "id" in header and "tolerans" in header and has_nom:
                i += 2
                while i < len(lines) and lines[i].strip().startswith("|"):
                    cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                    cells += [""] * (len(header) - len(cells))
                    row = dict(zip(header, cells))
                    if row.get("id"):
                        rows.append(row)
                    i += 1
                continue
        i += 1
    return rows


def parse_tol(s: str):
    """Return (lower, upper, is_percent) or None when no tolerance is given."""
    t = s.strip().strip("`").replace(" ", "").replace(",", ".").lower()
    if t in ("", "-", "belirtilmedi", "yok"):
        return None
    pct = t.endswith("%")
    if pct:
        t = t[:-1]
    m = re.fullmatch(r"(?:±|\+-|\+/-)(\d+(?:\.\d+)?)", t)
    if m:
        v = float(m.group(1))
        return (-v, v, pct)
    m = re.fullmatch(r"\+?(-?\d+(?:\.\d+)?)/(-?\d+(?:\.\d+)?)", t)
    if m:
        a, b = float(m.group(1)), float(m.group(2))
        return (min(a, b), max(a, b), pct)
    m = re.fullmatch(r"(\d+(?:\.\d+)?)", t)
    if m:
        v = float(m.group(1))
        return (-v, v, pct)
    raise ValueError(f"tolerans okunamadı: {s!r}")


def decimals(unit: str) -> int:
    u = unit.strip().lower()
    if u in ("mm³", "mm3", "mm²", "mm2", "g"):
        return 1
    if u in ("adet", ""):
        return 0
    return 2


def fmt(v, d):
    return f"{round(v, d) + 0.0:.{d}f}"


def judge(nominal, tol, measured):
    """nominal float, measured float. Return (delta, ok or None)."""
    delta = measured - nominal
    if tol is None:
        return delta, None
    lo, hi, pct = tol
    if pct:
        lo, hi = lo * abs(nominal) / 100.0, hi * abs(nominal) / 100.0
    return delta, (lo - EPS <= delta <= hi + EPS)


def build(rows, measured):
    out = ["| id | özellik | nominal | tolerans | ölçülen | fark | birim | sonuç | nasıl ölçüldü |",
           "|---|---|---|---|---|---|---|---|---|"]
    counts = {"GEÇTİ": 0, "KALDI": 0, "ÖLÇÜLEMEDİ": 0, "AÇIK": 0}
    for r in rows:
        rid = r["id"].strip("`")
        feat = r.get("özellik") or r.get("büyüklük") or ""
        nom_s = r.get("nominal") or r.get("beklenen") or ""
        tol_s = r.get("tolerans", "")
        unit = r.get("birim", "")
        how = r.get("nasıl ölçülür", "")
        d = decimals(unit)
        entry = measured.get(rid)
        if isinstance(entry, dict):
            how = entry.get("how") or how
            entry = entry.get("value")
        tol = parse_tol(tol_s)
        meas_s, delta_s = "ÖLÇÜLEMEDİ", ""
        if entry is None:
            result = "ÖLÇÜLEMEDİ"
            if rid not in measured:
                how = "ölçüm girilmedi"
        elif ".." in nom_s:
            a, b = (num(x) for x in nom_s.split("..", 1))
            if not isinstance(entry, list) or len(entry) != 2 or a is None or b is None:
                raise ValueError(f"{rid}: aralık satırı için [min, max] gerekli")
            d1, ok1 = judge(a, tol, float(entry[0]))
            d2, ok2 = judge(b, tol, float(entry[1]))
            meas_s = f"{fmt(float(entry[0]), d)}..{fmt(float(entry[1]), d)}"
            delta_s = f"{fmt(d1, d)} / {fmt(d2, d)}"
            result = "AÇIK" if tol is None else ("GEÇTİ" if ok1 and ok2 else "KALDI")
        else:
            nominal = num(nom_s)
            if nominal is None:
                meas_s = str(entry)
                result = "AÇIK" if str(entry).strip() != nom_s.strip() else "GEÇTİ"
            else:
                m = float(entry)
                delta, ok = judge(nominal, tol, m)
                meas_s, delta_s = fmt(m, d), fmt(delta, d)
                result = "AÇIK" if ok is None else ("GEÇTİ" if ok else "KALDI")
        counts[result] += 1
        out.append(f"| {rid} | {feat} | {nom_s} | {tol_s} | {meas_s} | {delta_s} | {unit} | {result} | {how} |")
    out.append("")
    out.append("Sonuç: " + ", ".join(f"{v} {k}" for k, v in counts.items()) + ".")
    return "\n".join(out) + "\n", counts


def main(argv) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    args = [a for a in argv if a != "--out"]
    out_path = None
    if "--out" in argv:
        k = argv.index("--out")
        if k + 1 >= len(argv):
            print("--out bir dosya adı ister", file=sys.stderr)
            return 2
        out_path = argv[k + 1]
        args.remove(out_path)
    if len(args) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        rows = parse_tables(Path(args[0]).read_text(encoding="utf-8"))
        measured = json.loads(Path(args[1]).read_text(encoding="utf-8"))
        if not rows:
            raise ValueError("şartnamede id / nominal / tolerans sütunlu tablo bulunamadı")
        table, counts = build(rows, measured)
    except (OSError, ValueError, json.JSONDecodeError) as e:
        print(f"hata: {e}", file=sys.stderr)
        return 2
    if out_path:
        Path(out_path).write_text(table, encoding="utf-8", newline="\n")
    sys.stdout.write(table)
    return 0 if counts["GEÇTİ"] == len(rows) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
