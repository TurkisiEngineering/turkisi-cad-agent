#!/usr/bin/env python3
"""Build the verification table of cad-verify from DESIGN_SPEC.md and measured values.

Usage:
    python verify_table.py DESIGN_SPEC.md measured.json [--out VERIFY_R1.md]

DESIGN_SPEC.md: every markdown table whose header has the columns `id`, `tolerans` and
`nominal` (or `beklenen`) is read. Optional columns: `özellik` / `büyüklük`, `birim`,
`nasıl ölçülür`.

measured.json: one key per row id, with no extra or duplicate keys. A value is
    80.003                                   a number
    [-40.001, 40.002]                        a range (nominal written as "a..b")
    "valid"                                  exact text (tolerance 0)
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
import math
import re
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path


def norm(s: str) -> str:
    return s.strip().strip("`").strip().replace("İ", "i").lower()


def cells(line):
    return [s.strip() for s in line.strip().removeprefix("|").removesuffix("|").split("|")]


def parse_tables(text: str):
    """Read measurement tables. Never silently truncate a row or skip a broken table."""
    rows = []
    seen = set()
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        i += 1
        if "|" not in line:
            continue
        header = [norm(c) for c in cells(line)]
        names = set(header)
        nominal = names & {"nominal", "beklenen"}
        if not nominal and "tolerans" not in names:
            if re.fullmatch(r"[dv]\d+", header[0]):
                raise ValueError(f"satır {i}: tablonun dışında ölçü satırı")
            continue
        if (not {"id", "tolerans"} <= names or len(nominal) != 1
                or len(names) != len(header) or "" in names):
            raise ValueError(f"satır {i}: ölçü tablosunun başlığı eksik veya yinelenmiş")
        separators = cells(lines[i]) if i < len(lines) else []
        if len(separators) != len(header) or any(not re.fullmatch(r":?-+:?", c) for c in separators):
            raise ValueError(f"satır {i + 1}: tablo ayracı hatalı")
        i += 1
        if i >= len(lines) or "|" not in lines[i]:
            raise ValueError(f"satır {i}: ölçü tablosu boş")
        while i < len(lines) and "|" in lines[i]:
            values = cells(lines[i])
            i += 1
            if len(values) != len(header):
                raise ValueError(f"satır {i}: sütun sayısı başlıkla uyuşmuyor")
            row = dict(zip(header, values))
            rid = row["id"] = row["id"].strip("`").strip()
            if not rid or rid.casefold() in seen:
                raise ValueError(f"satır {i}: boş veya yinelenen id {rid!r}")
            seen.add(rid.casefold())
            if not (row.get("nominal") or row.get("beklenen") or "").strip("`").strip():
                raise ValueError(f"{rid}: nominal değer eksik")
            rows.append(row)
    if not rows:
        raise ValueError("şartnamede id / nominal / tolerans sütunlu tablo bulunamadı")
    return rows


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"yinelenen JSON anahtarı: {key!r}")
        result[key] = value
    return result


def is_number(value):
    return type(value) is int or (type(value) is float and math.isfinite(value))


def validate_measured(measured):
    if not isinstance(measured, dict):
        raise ValueError("ölçümler bir JSON nesnesi olmalı")
    for rid, value in measured.items():
        if not isinstance(rid, str) or not rid.strip() or rid != rid.strip():
            raise ValueError(f"ölçü kimliği hatalı: {rid!r}")
        if isinstance(value, dict):
            if "value" not in value or value.keys() - {"value", "how"}:
                raise ValueError(f"{rid}: ölçüm nesnesinde value ve isteğe bağlı how beklenir")
            how = value.get("how", "")
            if not isinstance(how, str) or any(c in how for c in "\r\n|"):
                raise ValueError(f"{rid}: how tek bir tablo hücresine sığan metin olmalı")
            value = value["value"]
        if isinstance(value, list):
            if len(value) != 2 or not all(map(is_number, value)) or value[0] > value[1]:
                raise ValueError(f"{rid}: sıralı [min, max] gerekli")
        elif isinstance(value, str):
            if not value.strip() or any(c in value for c in "\r\n|"):
                raise ValueError(f"{rid}: ölçüm metni tek bir tablo hücresine sığmalı")
        elif value is not None and not is_number(value):
            raise ValueError(f"{rid}: sonlu sayı veya metin gerekli")


def json_number(text):
    """A conversion such as 1e-500 -> 0 must never turn an exact check into a pass."""
    value = float(text)
    if not math.isfinite(value) or Decimal(str(value)) != Decimal(text):
        raise ValueError(f"ölçüm kayıpsız okunamadı: {text}")
    return value


def load_measured(text: str):
    """Reject duplicate keys at every level before Python could overwrite evidence."""
    measured = json.loads(text, object_pairs_hook=unique_object, parse_float=json_number)
    validate_measured(measured)
    return measured


def num(s):
    try:
        value = Decimal(s.strip().strip("`").replace(",", "."))
    except InvalidOperation:
        return None
    if not value.is_finite() or not math.isfinite(float(value)) or (value and not float(value)):
        raise ValueError(f"sonlu sayı gerekli: {s!r}")
    return value


def parse_tol(s: str):
    """Return (lower, upper, is_percent) or None when no tolerance is given."""
    t = norm(s).replace(" ", "").replace(",", ".")
    if t in ("", "-", "belirtilmedi", "yok"):
        return None
    pct = t.endswith("%")
    if pct:
        t = t[:-1]
    m = re.fullmatch(r"(?:±|\+-|\+/-)?(\d+(?:\.\d+)?)", t)
    if m:
        v = num(m.group(1))
        return (-v, v, pct)
    m = re.fullmatch(r"([+-]?\d+(?:\.\d+)?)/([+-]?\d+(?:\.\d+)?)", t)
    if m:
        a, b = num(m.group(1)), num(m.group(2))
        return (min(a, b), max(a, b), pct)
    raise ValueError(f"tolerans okunamadı: {s!r}")


def decimals(unit: str) -> int:
    u = unit.strip().lower()
    if u in ("mm³", "mm3", "mm²", "mm2", "g"):
        return 1
    if u in ("adet", ""):
        return 0
    return 2


def fmt(v, d):
    return f"{v:z.{d}f}"


def judge(nominal, tol, measured):
    """Compare before rounding, without expanding the tolerance by an epsilon."""
    delta = Decimal(str(measured)) - nominal
    if tol is None:
        return delta, None
    lo, hi, pct = tol
    if pct:
        lo, hi = lo * abs(nominal) / 100, hi * abs(nominal) / 100
    return delta, (lo <= delta <= hi)


def build(rows, measured):
    validate_measured(measured)
    ids = {r["id"] for r in rows}
    if not ids or len(ids) != len(rows):
        raise ValueError("boş tablo veya yinelenen ölçü kimliği")
    if extra := measured.keys() - ids:
        raise ValueError(f"şartnamede olmayan ölçü kimliği: {sorted(extra)}")
    out = ["| id | özellik | nominal | tolerans | ölçülen | fark | birim | sonuç | nasıl ölçüldü |",
           "|---|---|---|---|---|---|---|---|---|"]
    counts = {"GEÇTİ": 0, "KALDI": 0, "ÖLÇÜLEMEDİ": 0, "AÇIK": 0}
    for r in rows:
        rid = r["id"]
        feat = r.get("özellik") or r.get("büyüklük") or ""
        nom_s = (r.get("nominal") or r.get("beklenen") or "").strip("`").strip()
        tol_s = r.get("tolerans", "")
        unit = r.get("birim", "")
        how = r.get("nasıl ölçülür", "")
        d = decimals(unit)
        entry = measured.get(rid)
        if isinstance(entry, dict):
            how = entry.get("how") or how
            entry = entry.get("value")
        tol = parse_tol(tol_s)
        if ".." in nom_s:
            a, b = (num(x) for x in nom_s.split("..", 1))
            if "..." in nom_s or a is None or b is None or a > b:
                raise ValueError(f"{rid}: nominal aralık hatalı")
        else:
            nominal = num(nom_s)
        meas_s, delta_s = "ÖLÇÜLEMEDİ", ""
        if entry is None:
            result = "ÖLÇÜLEMEDİ"
            if rid not in measured:
                how = "ölçüm girilmedi"
        elif ".." in nom_s:
            if not isinstance(entry, list):
                raise ValueError(f"{rid}: aralık satırı için [min, max] gerekli")
            d1, ok1 = judge(a, tol, entry[0])
            d2, ok2 = judge(b, tol, entry[1])
            meas_s = f"{fmt(entry[0], d)}..{fmt(entry[1], d)}"
            delta_s = f"{fmt(d1, d)} / {fmt(d2, d)}"
            result = "AÇIK" if tol is None else ("GEÇTİ" if ok1 and ok2 else "KALDI")
        elif nominal is None:
            if not isinstance(entry, str) or (tol is not None and tol != (0, 0, False)):
                raise ValueError(f"{rid}: metin için birebir karşılaştırma (tolerans 0) gerekli")
            meas_s = entry.strip()
            result = "AÇIK" if tol is None else ("GEÇTİ" if meas_s == nom_s else "KALDI")
        else:
            if not is_number(entry):
                raise ValueError(f"{rid}: sayısal ölçüm gerekli")
            delta, ok = judge(nominal, tol, entry)
            meas_s, delta_s = fmt(entry, d), fmt(delta, d)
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
        measured = load_measured(Path(args[1]).read_text(encoding="utf-8"))
        table, counts = build(rows, measured)
        if out_path:
            Path(out_path).write_text(table, encoding="utf-8", newline="\n")
    except (OSError, ValueError, ArithmeticError) as e:
        print(f"hata: {e}", file=sys.stderr)
        return 2
    sys.stdout.write(table)
    return 0 if counts["GEÇTİ"] == len(rows) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
