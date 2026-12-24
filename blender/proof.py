"""Read-only checks for run.py outputs. No bpy, media decoder or model execution."""
from graphlib import TopologicalSorter
import json
import math
from pathlib import Path
import re
import zlib


def require(ok, message):
    if not ok:
        raise ValueError(message)


def check_nodes(nodes, shot):
    require(isinstance(nodes, list) and nodes, "Sahne düğümleri eksik")
    parents, meshes = {}, set()
    for node in nodes:
        name, parent = node["name"], node["parent"]
        require(isinstance(name, str) and name.strip() and name not in parents
                and node["type"] in ("MESH", "EMPTY"), "Düğüm adı veya türü geçersiz")
        parents[name] = [] if parent is None else [parent]
        if node["type"] == "MESH":
            meshes.add(name)
        matrix = node["matrix_world"]
        require(isinstance(matrix, list) and len(matrix) == 4 and all(
            isinstance(row, list) and len(row) == 4 and all(
                type(x) in (int, float) and math.isfinite(x) for x in row) for row in matrix),
            f"{name} için dönüşüm matrisi geçersiz")
    order = set(TopologicalSorter(parents).static_order())
    require(meshes and order == parents.keys(), "Montajda geometri veya üst düğüm eksik")
    require(shot["materials"].keys() <= meshes | {"*"}, "Malzemenin hedefi eksik")
    for track in shot["tracks"]:
        require(set(track["nodes"]) <= order, "Hareketin hedefi eksik")


def check_source(path):
    with path.open("rb") as stream:
        header = stream.read(84)
    size = path.stat().st_size
    suffix = path.suffix.lower()
    if suffix == ".glb":
        ok = (header[:8] == b"glTF\x02\0\0\0" and int.from_bytes(header[8:12], "little") == size
              and header[16:20] == b"JSON" and size > 20)
    elif suffix == ".stl":
        count = int.from_bytes(header[80:84], "little")
        ok = (count > 0 and size == 84 + 50 * count) or header.lstrip().lower().startswith(b"solid")
    else:
        ok = header.lstrip().startswith(b"ISO-10303-21;")
    require(ok, f"Geçersiz kaynak başlığı: {path.name}")


def check_scene(path, version):
    require(re.fullmatch(r"\d+\.\d+\.\d+(?: .*)?", version), "Blender sürümü eksik veya hatalı")
    major, minor = map(int, version.split(".")[:2])
    with path.open("rb") as stream:
        # studio.py writes uncompressed files. Blender 5 uses a longer header.
        header = re.match(rb"BLENDER(17-01|[-_])[vV](\d{3,4})", stream.read(17))
        require(header and len(header[2]) == (4 if header[1] == b"17-01" else 3)
                and int(header[2]) == major * 100 + minor, "Sahne başlığı ve sürüm uyuşmuyor")
        block_size = {b"17-01": 32, b"-": 24, b"_": 20}[header[1]]
        stream.seek(-block_size, 2)
        require(stream.read(4) == b"ENDB", "Sahne dosyası yarım")


def check_png(path, shot):
    with path.open("rb") as stream:
        require(stream.read(8) == b"\x89PNG\r\n\x1a\n", "PNG başlığı geçersiz")
        data = False
        while True:
            first = stream.tell() == 8
            length = int.from_bytes(stream.read(4))
            kind = stream.read(4)
            require(len(kind) == 4 and first == (kind == b"IHDR"), "PNG yapısı geçersiz")
            if first:
                expected = shot["width"].to_bytes(4) + shot["height"].to_bytes(4)
                header = stream.peek(10)
                require(length == 13 and header[:8] == expected, "PNG boyutu uyuşmuyor")
                color = 6 if shot["background"] == "transparent" else 2
                require(header[9] == color, "PNG renk kanalları uyuşmuyor")
            if kind == b"IEND":
                require(length == 0, "PNG sonu geçersiz")
            if kind == b"IDAT" and length:
                data = True
            crc = zlib.crc32(kind)
            while length:
                chunk = stream.read(min(length, 65536))
                require(chunk, "PNG verisi eksik")
                crc = zlib.crc32(chunk, crc)
                length -= len(chunk)
            require(stream.read(4) == crc.to_bytes(4), "PNG sağlama toplamı hatalı")
            if kind == b"IEND":
                require(data and not stream.read(1), "PNG sonu geçersiz")
                return


def check_movie(path, shot):
    """Check the single-track, non-fragmented MP4 produced and decoded by run.py."""
    with path.open("rb") as stream:
        def boxes(start, end):
            result = {}
            while start < end:
                stream.seek(start)
                length = int.from_bytes(stream.read(4))
                tag = stream.read(4)
                if length == 1:
                    length = int.from_bytes(stream.read(8))
                require(len(tag) == 4 and stream.tell() <= start + length <= end and tag not in result,
                        "MP4 kutusu eksik veya yinelenmiş")
                start += length
                result[tag] = stream.tell(), start
            return result

        top = boxes(0, path.stat().st_size)
        require(next(iter(top), None) == b"ftyp" and top[b"mdat"][1] > top[b"mdat"][0], "MP4 başlığı geçersiz")
        movie = boxes(*top[b"moov"])
        track = boxes(*movie[b"trak"])
        media = boxes(*track[b"mdia"])
        info = boxes(*media[b"minf"])
        table = boxes(*info[b"stbl"])
        start, end = track[b"tkhd"]
        require(end - start >= 8, "MP4 görüntü boyutu eksik")
        stream.seek(end - 8)
        expected = (shot["width"] << 16).to_bytes(4) + (shot["height"] << 16).to_bytes(4)
        require(stream.read(8) == expected, "MP4 boyutu uyuşmuyor")
        start, end = table[b"stsz"]
        stream.seek(start + 8)
        require(end - start >= 12 and int.from_bytes(stream.read(4)) == shot["frames"], "MP4 kare sayısı hatalı")
        start, end = media[b"mdhd"]
        stream.seek(start)
        version = stream.read(1)
        require(version in (b"\x00", b"\x01"), "MP4 zaman başlığı geçersiz")
        unit = 8 if version == b"\x01" else 4
        stream.seek(start + 4 + 2 * unit)
        scale = int.from_bytes(stream.read(4))
        duration = int.from_bytes(stream.read(unit))
        require(stream.tell() <= end and scale and duration * shot["fps"] == scale * shot["frames"],
                "MP4 süresi veya kare hızı hatalı")


def verify(root, job, schema, fingerprint):
    """Bind both requested outputs to one manifest, one source revision and one scene."""
    folder = root / "render"
    manifest = folder / "manifest.json"
    hashes = fingerprint(root, [manifest])
    report = json.loads(manifest.read_text(encoding="utf-8"), object_pairs_hook=schema.unique)
    model = Path(job["model"])
    name = report["source"]
    if model.suffix.lower() in {".step", ".stp", ".glb", ".stl"}:
        require(name == model.name, "Render kaynağı modelle aynı olmalı")
    else:
        require(Path(name).stem == model.stem, "Render kaynağı model revizyonuyla uyuşmuyor")
    require(name == report["shot"]["source"], "Çekim ve manifest farklı kaynaklara bağlı")
    shot, source = schema.validate_shot(report["shot"], root)
    require(shot == report["shot"] and source == root / name, "Eksik çekim ayarı veya yanlış kaynak yolu")
    check_nodes(report["nodes"], shot)
    still, movie = "render" in job["outputs"], "animation" in job["outputs"]
    mode = "both" if still and movie else "still" if still else "animation"
    require(shot["output"] == mode, "Çekim türü istenen çıktılarla uyuşmuyor")
    files = ["scene.blend"]
    if still:
        files.append("still.png")
    if movie:
        files.append("animation.mp4")
    hashes.update(fingerprint(root, [source, *(folder / item for item in files)]))
    require(hashes[name] == report["source_sha256"], "Render kaynağının SHA-256 özeti değişti")
    require(report["files"] == {item: hashes[f"render/{item}"] for item in files},
            "Teslim dosyaları veya SHA-256 özetleri manifestle uyuşmuyor")
    check_source(source)
    check_scene(folder / "scene.blend", report["blender_version"])
    if still:
        check_png(folder / "still.png", shot)
    if movie:
        check_movie(folder / "animation.mp4", shot)
    return hashes
