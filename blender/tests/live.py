"""Run explicitly with Blender, Pillow, CadQuery and FFmpeg. No mock or conditional skip."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from PIL import Image

HERE = Path(__file__).resolve().parent
MODULE = HERE.parent
sys.path.insert(0, str(MODULE))
import run
import proof


def check_pixels(output, count):
    def orange_y(file):
        with Image.open(file) as im:
            rgb = im.convert("RGB")
            pixels = rgb.load()
            ys = [y for y in range(rgb.height) for x in range(rgb.width)
                  if (p := pixels[x, y])[0] > 135 and p[0] > 1.55 * p[1] and p[0] > 2 * p[2]]
            if len(ys) < .01 * rgb.width * rgb.height:
                raise AssertionError("Missing visible orange wheel")
            return sum(ys) / len(ys) / rgb.height

    first, mid, last = [orange_y(output / f"frames/{i:04}.png") for i in (1, count//2 + 1, count)]
    if not (mid < first - .05 and abs(last-first) < .02):
        raise AssertionError(f"Unexpected projected wheel travel: {first}, {mid}, {last}")
    if abs(orange_y(output / "still.png") - mid) > .025:
        raise AssertionError("Still is not the open pose")


def review(output):
    report = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
    for name, expected in report["files"].items():
        if run.digest(output / name) != expected:
            raise AssertionError(f"Output changed: {name}")
    proof.check_png(output / "still.png", report["shot"])
    proof.check_movie(output / "animation.mp4", report["shot"])
    proof.check_scene(output / "scene.blend", report["blender_version"])
    check_pixels(output, report["shot"]["frames"])
    subprocess.run([run.executable(), "-b", "--factory-startup", "--disable-autoexec",
                    str(output / "scene.blend"), "--python-exit-code", "1", "--python",
                    str(HERE / "reopen.py")], check=True, timeout=180)


def step_case(root):
    import cadquery as cq
    block = cq.Workplane().box(10, 20, 6)
    assembly = cq.Assembly(name="Pair")
    for name, x in (("Left", -30), ("Right", 30)):
        assembly.add(block, name=name, loc=cq.Location((x, 5, 20)))
    assembly.export(str(root / "pair.step"))
    job = root / "pair.json"
    job.write_text('{"source":"pair.step"}')
    report = run.run(job, root / "inspect", inspect=True)
    if any(abs(a-b) > 1e-5 for a, b in zip(report["span_m"], [.07, .02, .006])):
        raise AssertionError("STEP units or axes changed")
    if any(abs(a-b) > 1e-5 for a, b in zip(report["center_m"], [0, .005, .02])):
        raise AssertionError("STEP instance position changed")


def test_pipeline():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        step_case(root)
        job = json.loads((MODULE / "examples/assembly.json").read_text(encoding="utf-8"))
        shutil.copyfile(MODULE / "examples/drive.glb", root / "drive.glb")
        job.update(width=320, height=240, samples=3, frames=13, fps=12)
        path = root / "shot.json"
        path.write_text(json.dumps(job))
        output = root / "render"
        try:
            run.run(path, output)
            with Image.open(output / "still.png") as image:
                if "File" in image.info:
                    raise AssertionError("PNG discloses local file path")
            review(output)
        except Exception:
            if (output / "blender.log").is_file():
                print((output / "blender.log").read_text(errors="replace")[-2000:])
            raise


if __name__ == "__main__":
    if len(sys.argv) == 2:
        review(Path(sys.argv[1]).resolve())
    else:
        test_pipeline()
