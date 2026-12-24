"""Check the current CAD job's evidence, without loading or running the CAD model."""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/cad-verify/scripts"))
import verify_table as vt  # noqa: E402

MAGIC = {".png": b"\x89PNG\r\n\x1a\n", ".pdf": b"%PDF-", ".step": b"ISO-10303-21;", ".stp": b"ISO-10303-21;"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fingerprint(root, paths):
    """Only read nonempty, regular files inside this job. Stream potentially large scans."""
    hashes = {}
    for path in sorted(paths):
        require(path.resolve().is_relative_to(root) and path.is_file() and path.stat().st_size,
                f"Eksik, boş veya iş klasörü dışında: {path.name}")
        with path.open("rb") as f:
            hashes[path.relative_to(root).as_posix()] = hashlib.file_digest(f, "sha256").hexdigest()
    return hashes


def read(path):
    data = path.read_text(encoding="utf-8-sig").strip()
    require(data, f"{path.name} boş")
    return data


def sections(report, names):
    """Require one heading and actual text for each independent check."""
    for name in names:
        matches = re.findall(rf"^## {re.escape(name)}[ \t]*\n(.*?)(?=^#|\Z)", report, re.M | re.S)
        require(len(matches) == 1 and matches[0].strip(), f"Eksik ya da yinelenen kanıt: ## {name}")


def table_rows(text, field):
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if not line.strip().startswith("|"):
            continue
        columns = [vt.norm(x) for x in vt.cells(line)]
        if field not in columns:
            continue
        require(i + 1 < len(lines) and len(set(columns)) == len(columns)
                and len(vt.cells(lines[i+1])) == len(columns)
                and all(re.fullmatch(":?-+:?", s) for s in vt.cells(lines[i+1])), f"Hatalı tablo: {field}")
        for line in lines[i+2:]:
            if not line.strip().startswith("|"):
                break
            row = vt.cells(line)
            require(len(columns) == len(row), f"Eksik sütun: {line}")
            yield dict(zip(columns, row))


def specification(path):
    text = read(path)
    rows = vt.parse_tables(text)
    ids = {r["id"] for r in rows}
    require({"V0", "V1", "V2", "V3", "V4", "V5"} <= ids and "D1" in ids,
            "Şartnamede D1 ve V0..V5 zorunlu")
    reqs = []
    for row in table_rows(text, "gereksinim"):
        require(re.fullmatch(r"R[1-9]\d*", row["id"]) and row["gereksinim"] and row.get("nasıl kontrol edilir"),
                "R kimliği, gereksinim veya kontrol yöntemi eksik")
        reqs.append(row["id"])
    require("R1" in reqs and len(set(reqs)) == len(reqs), "R tablosu eksik veya kimlik yinelenmiş")
    questions = list(table_rows(text, "kritik mi"))
    for q in questions:
        require(vt.norm(q["kritik mi"]) == "hayır", f"Açık kritik soru: {q.get('id')}")
    for prefix, valid in (("R", reqs), ("Q", [q["id"] for q in questions])):
        found = re.findall(rf"^\s*\|\s*({prefix}\d+)\s*\|", text, re.M)
        require(found == valid, f"{prefix} tablosu dışında veya hatalı biçimde satır bulundu")
    for row in rows:
        key = row["id"]
        require(re.fullmatch(r"(?:D[1-9]\d*|V\d+)", key) and row.get("birim") and row.get("nasıl ölçülür")
                and (row.get("özellik") or row.get("büyüklük")), f"{key}: kimlik, özellik, birim ve yöntem gerekli")
        nom = row.get("nominal") or row["beklenen"]
        tol = vt.parse_tol(row["tolerans"])
        require(tol is not None, f"{key}: tolerans AÇIK")
        values = [vt.num(v) for v in nom.split("..")]
        require(all(v is not None for v in values), f"{key}: sayısal nominal gerekli")
        if key in {"V0", "V5"}:
            require(row["birim"] == "adet" and tol == (0, 0, False) and len(values) == 1 and values[0] >= 1
                    and values[0] == int(values[0]) and (key != "V5" or values[0] == 1),
                    f"{key}: geçerli katı ve kesin adet gerekli")
        elif key == "V1":
            require(row["birim"] in {"mm³", "mm3"} and len(values) == 1 and values[0] > 0,
                    "V1: mm³ cinsinden pozitif hacim gerekli")
        elif key in {"V2", "V3", "V4"}:
            require(row["birim"] == "mm" and len(values) == 2 and values[0] < values[1],
                    f"{key}: mm cinsinden min..max gerekli")
    vt.build(rows, {})  # also validate range syntax before modelling
    return rows, reqs


def compare(rows, path):
    data = vt.load_measured(read(path))
    table, counts = vt.build(rows, data)
    require(counts["GEÇTİ"] == len(rows), f"{path.name}: {counts}")
    for key, item in data.items():
        require(isinstance(item, dict) and item.get("how", "").strip(), f"{key}: ölçüm yöntemi (how) eksik")
    require(data["V1"]["value"] > 0, "Geçersiz hacim")
    return table.strip(), {k: v["value"] for k, v in data.items()}


def approved(report):
    decisions = re.findall(r"^KARAR:.*$", report, re.M)
    require(decisions == ["KARAR: APPROVED"] and report.startswith(decisions[0] + "\n"),
            "İlk satırda tek bir KARAR: APPROVED gerekli")
    for row in table_rows(report, "önem"):
        require(vt.norm(row["önem"]) == "küçük", f"Engelleyici bulgu: {row.get('id')}")
    require(not re.search(r"\|\s*(kritik|büyük|REVISE|KALDI|ÖLÇÜLEMEDİ)\s*\|", report, re.I),
            "Raporda engelleyici bulgu var")


def passing_rows(report, expected):
    rows = list(table_rows(report, "sonuç"))
    require(rows and all(r["sonuç"] == expected for r in rows), f"Tüm sonuç satırları {expected} olmalı")
    return rows


def check_measurements(report):
    rows = list(table_rows(report, "ölçülen"))
    ids = set()
    require(rows, "Ölçüm tablosu eksik")
    for r in rows:
        rid = r["id"]
        require(rid and rid not in ids and r["birim"] and r["nasıl ölçüldü"], "Ölçüm kimliği, birim veya yöntem hatalı")
        ids.add(rid)
        numbers = [vt.num(s) for s in r["ölçülen"].split("..")]
        require(all(v is not None for v in numbers) and (len(numbers) == 1 or
                len(numbers) == 2 and numbers[0] <= numbers[1]), f"{rid}: sayısal ölçüm eksik")
        if not r.get("nominal") or vt.parse_tol(r.get("tolerans", "")) is None:
            require(r["sonuç"] == "AÇIK", f"{rid}: kabul ölçütü yok")
        else:
            # Use the full-precision readback here. Rounded values can mask failures.
            value = [vt.json_number(str(v)) for v in numbers]
            _, counts = vt.build([r], {rid: value[0] if len(value) == 1 else value})
            require(r["sonuç"] in {"GEÇTİ", "KALDI"} and counts[r["sonuç"]] == 1,
                    f"{rid}: sonuç ölçümle çelişiyor")


def check_exchange(report):
    """The transfer limit is relative to the source, distinct from the part tolerance."""
    rows = list(table_rows(report, "aktarılan"))
    labels = {r["büyüklük"] for r in rows}
    limits = {f"sınır kutusu {axis}" for axis in "XYZ"}
    require({"katı sayısı", "hacim"} | limits <= labels and len(labels) == len(rows)
            and any(re.match(r"D[1-9]\d*\b", label) for label in labels), "STEP karşılaştırma tablosu eksik")
    for r in rows:
        key = r["büyüklük"]
        require(r["fark"] and r["birim"] and r["nasıl ölçüldü"], f"{key}: STEP karşılaştırma satırı eksik")
        tol = vt.parse_tol(r.get("aktarım toleransı", ""))
        require(tol is not None, f"{key}: aktarım toleransı eksik")
        values = []
        for column in ("kaynak", "aktarılan"):
            nums = [vt.num(v) for v in r[column].split("..")]
            require(all(v is not None for v in nums) and len(nums) == (2 if key in limits else 1),
                    f"{key}: kaynak ve hedef ölçümleri eksik")
            if key in limits:
                require(nums[0] < nums[1] and r["birim"] == "mm", f"{key}: geçersiz aralık")
            if key == "katı sayısı":
                require(tol == (0, 0, False) and nums[0] >= 1 and int(nums[0]) == nums[0] and r["birim"] == "adet",
                        "STEP katı sayısı veya toleransı hatalı")
            if key == "hacim":
                require(nums[0] > 0 and r["birim"] in {"mm³", "mm3"}, "STEP hacmi hatalı")
            values.append(nums)
        require(all(vt.judge(a, tol, b)[1] for a, b in zip(*values)), f"{key}: STEP aktarımı tolerans dışında")


def blender_module(name):
    """Only load the repository's own validators, and only for requested studio outputs."""
    from importlib.util import module_from_spec, spec_from_file_location

    path = Path(__file__).resolve().parents[1] / "blender" / f"{name}.py"
    spec = spec_from_file_location(f"cad_blender_{name}", path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def proof(root, job, stage):
    """Return file hashes and verdict. A negative review is a recorded event."""
    n, k = job["revision"], job["round"]
    stem = Path(job["model"]).stem
    model = root / job["model"]
    spec = root / "DESIGN_SPEC.md"
    verify = root / f"VERIFY_R{n}.md"
    measured = root / f"measured-r{n}.json"
    files = []
    verdict = "OK"
    if stage == "input":
        files = [root / "REQUEST.md"]
        originals = [p for p in (root / "girdi").rglob("*") if p.is_file()]
        if job["task"] in {"reverse", "edit"}:
            require(originals, "girdi/ altında özgün kaynak gerekli")
        files.extend(originals)
        if job["task"] in {"existing", "review"}:
            files.append(model)
    elif stage == "intake":
        files = [root / "RE_INTAKE.md", root / "PARAM_TABLE.md"]
    elif stage == "spec":
        files = [spec]
    elif stage == "model":
        files = [model, root / "MODEL_LOG.md"]
    elif stage == "verify":
        files = [verify, measured]
    elif stage == "review":
        check = root / f"REVIEW_R{k}.md"
        files = [check]
        fingerprint(root, files)
        report = read(check)
        if report.splitlines()[0] == f"KARAR: REVISE (tur {k} / 3)":
            require(re.search(rf"\bRV{k}-\d+\b", report), "REVISE için bulgu kimliği gerekli")
            return fingerprint(root, files), "REVISE"
        recheck = root / f"rechecked-r{n}.json"
        files += [recheck, root / f"views/{stem}-izo.png"]
        for axis in "xyz":
            pattern = f"{stem}-kesit-{axis}*.png"
            # Later output requests may add sections without changing the reviewer’s evidence.
            if stage in job["records"]:
                cuts = [root / name for name in job["records"][stage]["hashes"]
                        if Path(name).match(f"views/{pattern}")]
            else:
                cuts = list((root / "views").glob(pattern))
            require(cuts, f"İnceleme kesiti eksik: {axis}")
            files.extend(cuts)
        if job["task"] == "reverse":
            deviation = root / f"DEVIATION_R{n}.md"
            files.append(deviation)
    elif stage == "measure":
        files = [verify]
    elif stage == "dfm":
        files = [root / "DFM_REVIEW.md"]
    elif stage == "drawing":
        files = [root / "DRAWING_CHECK.md", root / f"{stem}-drawing.pdf"]
    elif stage in {"render", "animation"}:
        return blender_module("proof").verify(root, job, blender_module("shot"), fingerprint), verdict
    elif stage == "views":
        index = root / "VIEWS.md"
        fingerprint(root, [index])
        names = set(re.findall(r"[\w.+-]+\.png\b", read(index), re.I))
        require(names and all(name.startswith(f"{stem}-") for name in names),
                "Görünüş listesi boş veya revizyon hatalı")
        files = [index, *(root / "views" / name for name in names)]
    elif stage == "step":
        files = [root / f"EXCHANGE_R{n}.md"]
        files += [p for p in (root / f"{stem}.step", root / f"{stem}.stp") if p != model and p.exists()]
        require(len(files) == 2, "Tek bir STEP çıktısı gerekli")
    elif stage == "output-review":
        files = [root / f"OUTPUT_REVIEW_R{n}.md"]
    else:
        raise ValueError(f"Bilinmeyen aşama: {stage}")

    hashes = fingerprint(root, files)
    for path in files:
        suffix = path.suffix.lower()
        if suffix == ".md":
            read(path)
        if stage in {"review", "views", "step", "drawing"} and suffix in MAGIC:
            with path.open("rb") as f:
                require(f.read(len(MAGIC[suffix])) == MAGIC[suffix], f"Geçersiz dosya başlığı: {path.name}")
    if stage == "spec":
        specification(spec)
    elif stage == "verify":
        rows, _ = specification(spec)
        table, _ = compare(rows, measured)
        require(table in read(verify), "VERIFY tablosu ham ölçümlerle uyuşmuyor")
    elif stage == "review":
        approved(report)
        rows, reqs = specification(spec)
        sections(report, [*reqs, "Karşı test"])
        _, before = compare(rows, measured)
        _, after = compare(rows, recheck)
        differences = [key for key in before if before[key] != after[key]]
        if differences:
            sections(report, ["Ölçüm farkı"])
            explanation = report.split("## Ölçüm farkı\n", 1)[-1].split("\n#", 1)[0]
            for key in differences:
                require(re.search(rf"\b{key}\b", explanation), f"İki ölçüm farklı, {key} açıklaması eksik")
        for i in range(1, k):
            old = read(root / f"REVIEW_R{i}.md")
            for finding in set(re.findall(rf"\bRV{i}-\d+\b", old)):
                require(re.search(rf"\b{finding}\s+kapandı\b", report, re.I),
                        f"Önceki bulguya kapanış kaydı eksik: {finding}")
        if job["task"] == "reverse":
            data = read(deviation)
            require(data.startswith("SAPMA: UYGUN\n") and len(re.findall("^SAPMA:", data, re.M)) == 1,
                    "Sapma onayı eksik veya çelişkili")
            sections(data, ["Referans", "Kapsam", "Sapma"])
    elif stage == "measure":
        check_measurements(read(verify))
    elif stage == "drawing":
        rows, _ = specification(spec)
        dims = {row["id"] for row in rows if row["id"].startswith("D")}
        actual = []
        for r in passing_rows(read(files[0]), "AYNI"):
            require(all(r[c] for c in ("resimde", "model ölçülen", "fark", "birim", "görünüş")),
                    "Teknik resim ölçümü eksik")
            actual.append(r["id"])
        require(len(actual) == len(dims) and set(actual) == dims, "D satırları eksik, fazla veya mükerrer")
    elif stage == "dfm":
        for r in passing_rows(read(files[0]), "UYGUN"):
            require(r["kart"] and r["ölçülen"] and r["kart değeri"]
                    and (r.get("kural") or r.get("kural (kartın satırı)")), "DFM kanıtı eksik")
    elif stage == "step":
        check_exchange(read(files[0]))
    elif stage == "output-review":
        report = read(files[0])
        approved(report)
        sections(report, job["outputs"])
    return hashes, verdict
