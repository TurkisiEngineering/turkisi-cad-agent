"""Validated shot parameters and timeline shared by the CLI, Blender and tests."""
import json
import math
from pathlib import Path

DEFAULTS = {
    "output": "still", "width": 960, "height": 640, "frames": 48, "fps": 24,
    "samples": 24, "azimuth": -65, "elevation": 36, "orbit": 0, "still_at": 0,
    "background": "slate", "materials": {}, "tracks": [], "bevel_mm": 0,
}
PRESETS = {"steel", "graphite", "aluminum", "copper", "orange", "rubber", "ceramic"}


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def number(value, low, high, name):
    check(type(value) in (float, int) and low <= value <= high, f"Invalid {name}")
    return value


def vector(v, name):
    check(isinstance(v, list) and len(v) == 3, f"Expected XYZ for {name}")
    return [number(a, -1e7, 1e7, name) for a in v]


def validate_track(track):
    keys = {"nodes", "start", "end", "back", "offset_mm", "axis", "pivot_mm",
            "degrees", "ease", "teeth"}
    check(isinstance(track, dict) and not set(track) - keys, "Unknown track field")
    names = track.get("nodes")
    check(isinstance(names, list) and names and all(isinstance(n, str) and n for n in names)
          and len(names) == len(set(names)), "Unique target nodes required")
    start = number(track.get("start", 0), 0, 1, "start")
    end = number(track.get("end", 1), 0, 1, "end")
    check(start < end, "Track needs start < end")
    if "back" in track:
        back = track["back"]
        check(isinstance(back, list) and len(back) == 2, "Expected [return_start, return_end]")
        check(end <= number(back[0], 0, 1, "back") < number(back[1], 0, 1, "back"), "Invalid return")
    check(track.get("ease", "smooth") in ("linear", "smooth"), "Invalid easing")
    angle = number(track.get("degrees", 0), -36000, 36000, "degrees")
    check(angle or any(vector(track.get("offset_mm", [0]*3), "offset_mm")), "Empty track")
    if "offset_mm" in track:
        vector(track["offset_mm"], "offset_mm")
    if angle or "axis" in track:
        check(math.hypot(*vector(track.get("axis"), "axis")) > 1e-9, "Zero rotation axis")
    if angle or "pivot_mm" in track:
        vector(track.get("pivot_mm"), "pivot_mm")
    if "teeth" in track:
        pair = track["teeth"]
        check(angle and isinstance(pair, list) and len(pair) == 2 and
              all(type(z) is int and 0 < z <= 10000 for z in pair), "Expected gear teeth [driver, driven]")


def progress(track, t):
    def ramp(a, b):
        u = max(0, min(1, (t - a) / (b - a)))
        return u if track.get("ease") == "linear" else u * u * (3 - 2*u)
    amount = ramp(track.get("start", 0), track.get("end", 1))
    if "back" in track:
        amount -= ramp(*track["back"])
    return amount


def degrees(track, t):
    angle = track.get("degrees", 0) * progress(track, t)
    if "teeth" in track:
        driver, driven = track["teeth"]
        angle *= -driver / driven
    return angle


def unique(pairs):
    obj = dict(pairs)
    check(len(obj) == len(pairs), "Duplicate JSON key")
    return obj


def load_shot(job: Path):
    data = json.loads(job.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
    return validate_shot(data, job.resolve().parent)


def validate_shot(data, directory):
    check(isinstance(data, dict) and not set(data) - DEFAULTS.keys() - {"source", "stl_unit"},
          "Invalid shot or unknown field")
    shot = DEFAULTS | data
    name = shot.get("source")
    check(isinstance(name, str) and name and "/" not in name and "\\" not in name and ":" not in name,
          "Use a source filename next to the job")
    source = (directory / name).resolve(strict=True)
    check(source.is_file() and source.parent == directory.resolve(), "Source must stay next to the job")
    ext = source.suffix.lower()
    check(ext in {".glb", ".stl", ".step", ".stp"}, "Expected GLB, STL or STEP")
    if ext == ".stl":
        check(shot.get("stl_unit") in ("mm", "m", "in"), "STL requires stl_unit (mm, m or in)")
    else:
        check("stl_unit" not in shot, "Only STL needs units")
    for key, low, high in [("width", 64, 4096), ("height", 64, 4096), ("fps", 1, 120),
                           ("frames", 2, 1200), ("samples", 1, 1024)]:
        check(type(shot[key]) is int and low <= shot[key] <= high, f"Invalid {key}")
    check(not shot["width"] % 2 and not shot["height"] % 2, "Use even dimensions")
    for key, low, high in [("elevation", 1, 90), ("azimuth", -360, 360), ("orbit", -720, 720),
                           ("still_at", 0, 1), ("bevel_mm", 0, 10)]:
        number(shot[key], low, high, key)
    check(shot["background"] in ("slate", "white", "transparent"), "Invalid background")
    check(shot["output"] in ("still", "animation", "both"), "Invalid output")
    check(isinstance(shot["materials"], dict) and
          all(isinstance(v, str) and v in PRESETS for v in shot["materials"].values()), "Invalid material")
    check(isinstance(shot["tracks"], list), "Expected a list of tracks")
    for track in shot["tracks"]:
        validate_track(track)
    if shot["output"] != "still":
        check(shot["tracks"] or shot["orbit"], "Animation requires motion")
        check(shot["background"] != "transparent", "MP4 requires an opaque background")
        count = shot["frames"]
        for track in shot["tracks"]:
            check(any(progress(track, i / (count - 1)) > 0 for i in range(1, count)),
                  "No frame samples this track. Increase frames or adjust timing.")
    return shot, source
