"""Pure Python checks, no Blender or third-party imports."""
import json
import math
from pathlib import Path
import struct
import sys
import tempfile
import unittest

MODULE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MODULE))
import context
import run
import shot


class Shots(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.source = self.folder / "test.glb"
        self.source.touch()

    def read(self, **updates):
        return shot.validate_shot({"source": "test.glb", **updates}, self.folder)

    def test_invalid_input(self):
        for change in ({"samples": True}, {"width": 513}, {"fps": 0}, {"orbit": math.nan},
                       {"source": "../test.glb"}, {"python": "x"}, {"materials": {"*": "oops"}},
                       {"output": "animation"}, {"tracks": [{"nodes": ["A"], "degrees": 5}]},
                       {"tracks": [{"nodes": ["B"], "offset_mm": [0, 0, 0]}]},
                       {"tracks": [{"nodes": ["C"], "end": .7, "offset_mm": [0, 1, 0], "back": [.5, 1]}]}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.read(**change)
        with self.assertRaises(ValueError):
            json.loads('{"width":2,"width":4}', object_pairs_hook=shot.unique)

    def test_unsampled_motion_and_invalid_optional_rotation(self):
        move = {"nodes": ["A"], "end": .4, "back": [.6, 1], "offset_mm": [10, 0, 0]}
        with self.assertRaises(ValueError):
            self.read(output="animation", tracks=[move], frames=2)
        self.read(output="animation", tracks=[move], frames=3)
        for field in ({"pivot_mm": None}, {"axis": [0, 0, 0]}):
            with self.assertRaises(ValueError):
                self.read(tracks=[move | field])

    def test_stl_explicit_units(self):
        (self.folder / "part.stl").touch()
        with self.assertRaises(ValueError):
            self.read(source="part.stl")
        self.read(source="part.stl", stl_unit="mm")

    def test_glb_input_is_self_contained_and_static(self):
        for data in [{"images": [{"uri": "../face.png"}]}, {"buffers": [{"uri": "https://example.org"}]},
                     {"animations": [{}]}, {"skins": [{}]}]:
            encoded = json.dumps(data).encode()
            self.source.write_bytes(struct.pack("<4sIII4s", b"glTF", 2, len(encoded) + 20,
                                                len(encoded), b"JSON") + encoded)
            with self.assertRaises(ValueError):
                run.check_glb(self.source)
        run.check_glb(MODULE / "examples/drive.glb")

    def test_gear_ratio_at_each_frame_and_return(self):
        driver = {"nodes": ["A"], "pivot_mm": [0, 0, 0], "axis": [0, 0, 1], "degrees": 720,
                  "ease": "linear", "end": .45, "back": [.55, 1]}
        follower = dict(driver, nodes=["B"], teeth=[36, 24])
        self.read(tracks=[driver, follower])
        for i in range(101):
            a, b = [shot.degrees(track, i/100) for track in (driver, follower)]
            self.assertAlmostEqual(36 * a + 24 * b, 0)
        self.assertEqual([shot.degrees(follower, t) for t in (0, .5, 1)], [0, -1080, 0])
        with self.assertRaises(ValueError):
            self.read(tracks=[dict(follower, teeth=[36, 0])])

    def test_progressive_loading(self):
        self.assertEqual(set(context.topics()), {"cad", "studio", "surface", "motion", "mcp", "review"})
        self.assertEqual([path for path, _ in context.selected(["motion", "motion"])],
                         ["skills/studio/SKILL.md", "docs/motion.md"])
        with self.assertRaises(KeyError):
            list(context.selected(["../README.md"]))

    def test_shipped_jobs(self):
        for job in (MODULE / "examples").glob("*.json"):
            with self.subTest(job=job):
                shot.load_shot(job)
