"""Run one fixed Blender script with a local declarative shot. Python 3.11+."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys

from shot import load_shot

HERE = Path(__file__).resolve().parent


def executable():
    found = os.environ.get("BLENDER_BIN") or shutil.which("blender")
    if not found and os.name == "nt" and os.environ.get("ProgramFiles"):
        base = Path(os.environ["ProgramFiles"]) / "Blender Foundation"
        found = next(iter(sorted(base.glob("Blender */blender.exe"), reverse=True)), None)
    if not found:
        raise ValueError("Set BLENDER_BIN to the Blender executable.")
    return str(found)


def check_glb(path):
    # Do not let Blender follow a sidecar path or remote URI from the input.
    with path.open("rb") as f:
        magic, version, size, length, chunk = struct.unpack("<4sIII4s", f.read(20))
        if (magic, version, size, chunk) != (b"glTF", 2, path.stat().st_size, b"JSON") or length > 32 << 20:
            raise ValueError("Expected GLB 2.0 with a JSON chunk <= 32 MiB")
        gltf = json.loads(f.read(length))
    if any("uri" in item for key in ("buffers", "images") for item in gltf.get(key, [])):
        raise ValueError("Use a self-contained GLB without external URIs")
    if gltf.get("animations") or gltf.get("skins"):
        raise ValueError("Supply the rigid assembly in its rest pose without clips or skins")


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def prepare(source, output):
    if source.suffix.lower() in (".step", ".stp"):
        try:
            import cadquery as cq
        except ImportError as exc:
            raise ValueError("STEP requires cadquery==2.8.0 in the launcher environment") from exc
        assembly = cq.Assembly.load(str(source), importType="STEP", unit="MM")
        source = output / "transfer.glb"
        # Convert both mesh coordinates and instance translations. A simple GLB
        # export can leave numeric CAD millimetres in a metre-based scene.
        from cadquery.occ_impl.assembly import toCAF
        from OCP.Message import Message_ProgressRange
        from OCP.RWGltf import RWGltf_CafWriter
        from OCP.RWMesh import RWMesh_CoordinateSystem as Axes
        from OCP.TCollection import TCollection_AsciiString
        from OCP.TColStd import TColStd_IndexedDataMapOfStringString

        _, document = toCAF(assembly, True, True, .03, .1)
        writer = RWGltf_CafWriter(TCollection_AsciiString(str(source)), True)
        converter = writer.ChangeCoordinateSystemConverter()
        converter.SetInputLengthUnit(.001)
        converter.SetOutputLengthUnit(1.)
        converter.SetInputCoordinateSystem(Axes.RWMesh_CoordinateSystem_Zup)
        converter.SetOutputCoordinateSystem(Axes.RWMesh_CoordinateSystem_glTF)
        writer.SetMergeFaces(True)
        if not writer.Perform(document, TColStd_IndexedDataMapOfStringString(), Message_ProgressRange()):
            raise ValueError("STEP tessellation failed")
    if source.suffix.lower() == ".glb":
        check_glb(source)
    return source


def encode(output, fps, count):
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        import imageio_ffmpeg
        ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    mp4 = output / "animation.mp4"
    subprocess.run([ffmpeg, "-nostdin", "-loglevel", "error", "-n", "-framerate", str(fps),
                    "-start_number", "1", "-i", str(output / "frames/%04d.png"),
                    "-frames:v", str(count), "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p",
                    "-movflags", "+faststart", str(mp4)], check=True, timeout=900)
    # Decode the finished movie. A truncated encode must not pass as a complete animation.
    proc = subprocess.run([ffmpeg, "-nostdin", "-loglevel", "error", "-xerror", "-i", str(mp4),
                           "-progress", "pipe:1", "-f", "null", "-"], check=True,
                          stdout=subprocess.PIPE, text=True, timeout=900)
    actual = [int(s[6:]) for s in proc.stdout.splitlines() if s.startswith("frame=")]
    if not actual or actual[-1] != count:
        raise ValueError("Movie frame count mismatch")


def run(job, output, inspect=False):
    job = job.resolve(strict=True)
    shot, source = load_shot(job)
    source_hash = digest(source)
    blender = executable()
    output = output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    scene_input = prepare(source, output)
    config = dict(shot, path=str(scene_input), inspect=inspect)
    # Absolute paths go only to the temporary handoff.
    handoff = output / "_input.json"
    handoff.write_text(json.dumps(config), encoding="utf-8")
    try:
        with (output / "blender.log").open("wb") as log:
            subprocess.run([blender, "-b", "--factory-startup", "--disable-autoexec",
                            "--python-exit-code", "1", "-t", "8", "--python",
                            str(HERE / "studio.py"), "--", str(handoff)],
                           stdout=log, stderr=subprocess.STDOUT, check=True, timeout=7200)
    finally:
        handoff.unlink(missing_ok=True)
    report = json.loads((output / "scene.json").read_text(encoding="utf-8"))
    assets = []
    if not inspect:
        assets.append("scene.blend")
        if shot["output"] in ("still", "both"):
            assets.append("still.png")
        if shot["output"] in ("animation", "both"):
            for i in range(1, shot["frames"] + 1):
                if not (output / f"frames/{i:04}.png").stat().st_size:
                    raise ValueError(f"Empty frame {i}")
            encode(output, shot["fps"], shot["frames"])
            assets.append("animation.mp4")
    if digest(source) != source_hash:
        raise ValueError("Source changed during rendering")
    report.update(source=source.name, source_sha256=source_hash, shot=shot,
                  files={name: digest(output / name) for name in assets})
    (output / "manifest.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job", type=Path)
    parser.add_argument("--out", type=Path, required=True, help="New directory")
    parser.add_argument("--inspect", action="store_true", help="Import and list nodes only")
    args = parser.parse_args()
    try:
        result = run(args.job, args.out, args.inspect)
        print(json.dumps(result["nodes"] if args.inspect else result["files"], indent=2))
    except Exception as exc:
        print(f"Failed: {exc}. Check {args.out}/blender.log if present.", file=sys.stderr)
        sys.exit(1)
