#!/usr/bin/env python3
"""Read the header and a few entity counts of a STEP (ISO 10303-21) file.

Usage:
    python step_header.py model.step [more.step ...]

Prints, per file: FILE_SCHEMA (with the application protocol it usually means),
FILE_NAME fields (originating system, preprocessor, timestamp), the length and
angle units declared in the file, and counts of a few entities (solids, shells,
products, assembly links). This is text inspection of the file only. It does not
measure geometry: after import, measure a known dimension in the CAD program.
Standard library only.
"""
from __future__ import annotations

import re
import sys
from collections import Counter
from pathlib import Path

# Schema name prefix -> usual application protocol. Shown as "muhtemel" (likely).
SCHEMAS = [
    ("AP242_MANAGED_MODEL_BASED_3D_ENGINEERING", "AP242"),
    ("AP203_CONFIGURATION_CONTROLLED_3D_DESIGN", "AP203 ed2"),
    ("AUTOMOTIVE_DESIGN", "AP214"),
    ("CONFIG_CONTROL_DESIGN", "AP203"),
]
ENTITIES = [
    "MANIFOLD_SOLID_BREP",
    "BREP_WITH_VOIDS",
    "SHELL_BASED_SURFACE_MODEL",
    "GEOMETRIC_CURVE_SET",
    "PRODUCT",
    "NEXT_ASSEMBLY_USAGE_OCCURRENCE",
    "COLOUR_RGB",
]
ENTITY_RE = re.compile(r"#\d+\s*=\s*([A-Z0-9_]+)\s*\(")


def strings(s: str):
    return re.findall(r"'((?:[^']|'')*)'", s)


def header_call(header: str, name: str):
    m = re.search(name + r"\s*\((.*?)\)\s*;", header, re.S)
    return m.group(1) if m else None


def units(data: str):
    found = []
    for m in re.finditer(r"SI_UNIT\s*\(\s*(\.[A-Z]+\.|\$|\*)\s*,\s*\.([A-Z]+)\.\s*\)", data):
        prefix = m.group(1).strip(".") if m.group(1).startswith(".") else ""
        found.append((prefix + " " + m.group(2)).strip())
    for m in re.finditer(r"CONVERSION_BASED_UNIT\s*\(\s*'([^']*)'", data):
        found.append("conversion: " + m.group(1))
    return sorted(set(found))


def inspect(path: Path) -> str:
    text = path.read_text(encoding="utf-8", errors="replace")
    out = [f"== {path}"]
    if "ISO-10303-21" not in text[:200]:
        out.append("  uyarı: dosya 'ISO-10303-21' ile başlamıyor, STEP Part 21 olmayabilir")
    hm = re.search(r"HEADER\s*;(.*?)ENDSEC\s*;", text, re.S)
    header = hm.group(1) if hm else ""
    schema = header_call(header, "FILE_SCHEMA")
    names = strings(schema) if schema else []
    out.append(f"  FILE_SCHEMA: {', '.join(names) if names else 'bulunamadı'}")
    for n in names:
        for prefix, ap in SCHEMAS:
            if n.upper().startswith(prefix):
                out.append(f"  uygulama protokolü (muhtemel): {ap}")
                break
    fn = header_call(header, "FILE_NAME")
    if fn:
        s = strings(fn)
        labels = ["ad", "zaman", "yazar", "kurum", "önişlemci", "kaynak sistem", "yetki"]
        for label, value in zip(labels, s):
            if value and label in ("ad", "zaman", "önişlemci", "kaynak sistem"):
                out.append(f"  {label}: {value}")
    dm = re.search(r"DATA\s*;(.*)", text, re.S)
    data = dm.group(1) if dm else text
    u = units(data)
    out.append(f"  birimler: {', '.join(u) if u else 'bulunamadı'}")
    counts = Counter(ENTITY_RE.findall(data))
    for e in ENTITIES:
        out.append(f"  {e}: {counts.get(e, 0)}")
    return "\n".join(out)


def main(argv) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if not argv:
        print(__doc__)
        return 2
    code = 0
    for a in argv:
        p = Path(a)
        if not p.is_file():
            print(f"== {a}\n  hata: dosya yok")
            code = 2
            continue
        print(inspect(p))
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
