"""Exercise CLI handoffs with synthetic evidence. These tests never load or approve a CAD model."""
import hashlib
import io
import json
import sys
import tempfile
import unittest
import zlib
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import workflow  # noqa: E402
import evidence  # noqa: E402

SPEC = """| id | gereksinim | nasıl kontrol edilir | kaynak |
|---|---|---|---|
| R1 | Tek katı | V0, V5 | test |

| id | özellik | nominal | tolerans | birim | nasıl ölçülür |
|---|---|---|---|---|---|
| D1 | genişlik | 2 | ±0.1 | mm | yüzler arası |
| V0 | katı sayısı | 1 | 0 | adet | katı sorgusu |
| V1 | hacim | 8 | ±0.1 | mm³ | hacim |
| V2 | sınır kutusu X | 0..2 | 0 | mm | X uçları |
| V3 | sınır kutusu Y | 0..2 | 0 | mm | Y uçları |
| V4 | sınır kutusu Z | 0..2 | 0 | mm | Z uçları |
| V5 | geçerlilik | 1 | 0 | adet | geçerlilik sorgusu |
"""
VALUES = {"D1": 2, "V0": 1, "V1": 8, "V2": [0, 2], "V3": [0, 2], "V4": [0, 2], "V5": 1}
APPROVAL = "KARAR: APPROVED\n## R1\nV0 ve V5 tekrar ölçüldü.\n## Karşı test\nİç boşluk için kesitler incelendi."
VIEWS = ("izo", "kesit-x1", "kesit-y1", "kesit-z1")
STEP = """| büyüklük | kaynak | aktarılan | fark | birim | nasıl ölçüldü | aktarım toleransı |
|---|---|---|---|---|---|---|
| katı sayısı | 1 | 1 | 0 | adet | katı sorgusu | 0 |
| hacim | 8 | 8 | 0 | mm³ | hacim | ±0.1% |
| sınır kutusu X | 0..2 | 0..2 | 0 / 0 | mm | X uçları | 0 |
| sınır kutusu Y | 0..2 | 0..2 | 0 / 0 | mm | Y uçları | 0 |
| sınır kutusu Z | 0..2 | 0..2 | 0 / 0 | mm | Z uçları | 0 |
| D1 genişlik | 2 | 2 | 0 | mm | yüzler arası | ±0.01 |
"""


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.write("REQUEST.md", "Synthetic test request")

    def write(self, name, data):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        header = {".png": b"\x89PNG\r\n\x1a\n", ".step": b"ISO-10303-21;", ".pdf": b"%PDF-"}
        path.write_bytes(header.get(path.suffix, b"") + data.encode("utf-8"))

    def cli(self, command, *args, code=0):
        output = io.StringIO()
        with redirect_stdout(output), redirect_stderr(output):
            result = workflow.main([command, str(self.root), *args])
        self.assertEqual(result, code, f"{command} {args} -> {output.getvalue()}")
        return output.getvalue()

    def init(self, task="model", *outputs, code=0):
        options = ["--outputs", *outputs] if outputs else []
        self.cli("init", "--task", task, "--program", "build123d", "--model", "box-r1.py", *options, code=code)

    def record(self, stage, actor=None, code=0):
        return self.cli("record", stage, "--actor", actor or f"session-{stage}", code=code)

    def model(self, n=1, actor=None):
        self.write("DESIGN_SPEC.md", SPEC)
        self.record("spec")
        self.write(f"box-r{n}.py", f"# fixture revision {n}")
        self.write("MODEL_LOG.md", f"r{n}")
        self.record("model", actor)

    def measurements(self, n=1, review=False, **changes):
        method = "rechecked" if review else "measured"
        data = {k: {"value": v, "how": f"{method} {k}"} for k, v in (VALUES | changes).items()}
        self.write(f"{method}-r{n}.json", json.dumps(data))
        if not review:
            table, _ = evidence.vt.build(evidence.vt.parse_tables(SPEC), data)
            self.write(f"VERIFY_R{n}.md", table)

    def review_evidence(self, n=1, k=1):
        self.measurements(n, review=True)
        for view in VIEWS:
            self.write(f"views/box-r{n}-{view}.png", f"synthetic {view}")
        self.write(f"REVIEW_R{k}.md", APPROVAL)

    def test_shortcuts_and_invalid_jobs(self):
        for args in [("existing",), ("existing", "drawing"), ("model", "measure"),
                     ("model", "step", "step"), ("reverse",), ("edit",), ("review",)]:
            with self.subTest(args=args):
                self.init(*args, code=2)
        self.assertFalse((self.root / workflow.STATE).exists())
        self.init()
        self.init(code=2)
        self.record("review", code=2)
        self.cli("check", code=1)

    def test_incomplete_spec_blocks_modelling(self):
        self.init()
        for spec in [SPEC.replace("±0.1", "belirtilmedi"), SPEC.replace("V5 |", "V6 |"),
                     SPEC + "\n| id | soru | kritik mi |\n|---|---|---|\n| Q1 | units? | evet |"]:
            self.write("DESIGN_SPEC.md", spec)
            self.record("spec", code=2)
        self.cli("check", code=1)

    def test_shipped_example_spec_is_machine_readable(self):
        rows, requirements = evidence.specification(ROOT / "skills/design-spec/references/design-spec-template.md")
        self.assertIn("D1", {row["id"] for row in rows})
        self.assertIn("R1", requirements)

    def test_edit_requires_independent_verification_and_review(self):
        self.write("girdi/original.py", "# original")
        self.init("edit")
        self.model()
        self.measurements()
        self.record("verify", " SESSION-MODEL ", code=2)
        self.record("verify")
        self.cli("check", code=1)
        self.review_evidence()
        for actor in ("session-model", "session-spec", "session-verify", " "):
            self.record("review", actor, code=2)
        self.record("review")
        self.assertIn("READY", self.cli("check"))
        for name in ("REQUEST.md", "girdi/original.py", "DESIGN_SPEC.md", "box-r1.py",
                     "measured-r1.json", "VERIFY_R1.md", "rechecked-r1.json", "REVIEW_R1.md",
                     "views/box-r1-izo.png"):
            with self.subTest(stale=name):
                path = self.root / name
                original = path.read_bytes()
                path.write_bytes(original + b"\n")
                self.cli("check", code=2)
                path.write_bytes(original)
        self.cli("check")

    def test_raw_values_override_optimistic_report_and_failed_verify_does_not_use_a_round(self):
        self.init()
        self.model()
        self.measurements()
        for wrong in ({"D1": 3}, {"V5": 0}, {"V0": 2}, {"V2": [0, 3]}, {"V1": None}):
            self.write("measured-r1.json", json.dumps({k: {"value": v, "how": "measured"}
                                                        for k, v in (VALUES | wrong).items()}))
            self.record("verify", code=2)
        self.cli("revise", "--model", "box-r2.py")
        self.model(2, actor="second-modeler")
        self.measurements(2)
        self.record("verify")
        self.review_evidence(n=2, k=1)
        self.record("review", "session-model", code=2)
        self.record("review")
        self.cli("check")

    def test_unsubstantiated_or_conflicting_approvals(self):
        self.init()
        self.model()
        self.measurements()
        self.record("verify")
        self.review_evidence()
        for bad in ["KARAR: APPROVED", APPROVAL.replace("## R1", "## R2"),
                    APPROVAL + "\nKARAR: REVISE", APPROVAL.replace("## Karşı test", "## other"),
                    APPROVAL + "\n| id | önem |\n|---|---|\n| RV1-01 | kritik |"]:
            self.write("REVIEW_R1.md", bad)
            self.record("review", code=2)
        self.write("REVIEW_R1.md", APPROVAL)
        self.measurements(review=True, D1=2.09)
        self.record("review", code=2)
        self.write("REVIEW_R1.md", APPROVAL + "\n## Ölçüm farkı\nV1 başka yöntemle kontrol edildi.")
        self.record("review", code=2)
        self.measurements(review=True)
        (self.root / "views/box-r1-kesit-y1.png").unlink()
        self.record("review", code=2)

    def test_revision_must_address_previous_findings(self):
        self.init()
        self.model()
        self.measurements()
        self.record("verify")
        self.write("REVIEW_R1.md", "KARAR: REVISE (tur 1 / 3)\nRV1-01 Kesitte boşluk var.")
        self.record("review", code=1)
        self.cli("revise", "--model", "box-r3.py", code=2)
        self.cli("revise", "--model", "box-r2.py")
        self.model(2)
        self.measurements(2)
        self.record("verify")
        self.review_evidence(n=2, k=2)
        self.record("review", code=2)
        self.write("REVIEW_R2.md", APPROVAL + "\nRV1-01 açık.")
        self.record("review", code=2)
        self.write("REVIEW_R2.md", APPROVAL + "\nRV1-01 kapandı. X kesitinde boşluk yok.")
        self.record("review")
        self.cli("check")
        self.write("REVIEW_R1.md", "changed")
        self.cli("check", code=2)

    def test_third_rejection_escalates_without_a_fourth_review(self):
        self.init()
        for n in range(1, 4):
            if n > 1:
                self.cli("revise", "--model", f"box-r{n}.py")
            self.model(n)
            self.measurements(n)
            self.record("verify")
            self.write(f"REVIEW_R{n}.md", f"KARAR: REVISE (tur {n} / 3)\nRV{n}-01 Kesitte boşluk var.")
            self.record("review", code=1)
            self.assertIn("ESCALATE" if n == 3 else "REVISE", self.cli("check", code=1))
        self.cli("revise", "--model", "box-r4.py", code=2)
        self.assertIn("ESCALATE", self.cli("check", code=1))

    def test_reverse_requires_intake_and_a_supported_deviation_verdict(self):
        self.write("girdi/scan.stl", "synthetic scan")
        self.init("reverse")
        self.write("RE_INTAKE.md", "scan.stl")
        self.record("intake", code=2)
        self.write("PARAM_TABLE.md", "D1 from scan")
        self.record("intake")
        self.model()
        self.measurements()
        self.record("verify")
        self.review_evidence()
        self.record("review", code=2)
        sections = "\n## Referans\nscan.stl\n## Kapsam\nD1\n## Sapma\n0 mm"
        self.write("DEVIATION_R1.md", "SAPMA: AÇIK" + sections)
        self.record("review", code=2)
        self.write("DEVIATION_R1.md", "SAPMA: UYGUN" + sections)
        self.record("review", "session-intake", code=2)
        self.record("review")
        self.cli("check")

    def test_existing_outputs_have_separate_scope_and_require_one_review_of_all_files(self):
        self.write("box-r1.py", "# source")
        self.init("existing", "views", "measure", "step")
        self.write("VERIFY_R1.md", "No measurements yet.")
        self.record("measure", code=2)
        self.write("VERIFY_R1.md", "| id | özellik | nominal | tolerans | ölçülen | fark | birim | sonuç | nasıl ölçüldü |\n"
                   "|---|---|---|---|---|---|---|---|---|\n| D1 | genişlik | | | 2 | | mm | AÇIK | yüzler arası |")
        self.record("measure")
        self.write("EXCHANGE_R1.md", STEP)
        self.record("step", code=2)
        self.write("box-r1.step", "synthetic STEP")
        self.write("EXCHANGE_R1.md", STEP.replace("katı sayısı | 1 | 1", "katı sayısı | 1 | 2"))
        self.record("step", code=2)
        self.write("EXCHANGE_R1.md", STEP)
        self.record("step")
        self.write("views/box-r1-izo.png", "synthetic image")
        self.write("VIEWS.md", "views/box-r1-izo.png")
        self.record("views")
        partial = "KARAR: APPROVED\n## measure\nD1\n## step\nbox-r1.step"
        self.write("OUTPUT_REVIEW_R1.md", partial)
        self.record("output-review", code=2)
        self.write("OUTPUT_REVIEW_R1.md", partial + "\n## views\nbox-r1-izo.png")
        self.record("output-review", "session-step", code=2)
        self.record("output-review")
        self.assertIn("yalnız çıktı", self.cli("check"))
        self.write("box-r1.step", "modified STEP")
        self.cli("check", code=2)

    def test_blender_routing_is_opt_in(self):
        with patch.object(evidence, "blender_module", side_effect=AssertionError("unexpected Blender load")):
            for outputs in (["views"], ["step", "measure"], ["animation"], ["render"], ["animation", "render"]):
                with self.subTest(outputs=outputs):
                    output = io.StringIO()
                    with redirect_stdout(output):
                        self.assertEqual(workflow.main(["plan", "--task", "existing", "--outputs", *outputs]), 0)
                    lines = output.getvalue().splitlines()
                    count = len({"animation", "render"}.intersection(outputs))
                    self.assertEqual(sum("blender/INDEX.md" in line for line in lines), int(count > 0))
                    self.assertEqual(sum(line.endswith(" renderer") for line in lines), count + int("views" in outputs))
                    self.assertEqual(sum("output-reviewer" in line for line in lines), 1)
            self.write("box-r1.py", "# source")
            self.init("existing", "views")
            self.write("views/box-r1-izo.png", "synthetic image")
            self.write("VIEWS.md", "views/box-r1-izo.png")
            self.record("views")
            self.write("OUTPUT_REVIEW_R1.md", "KARAR: APPROVED\n## views\nbox-r1-izo.png")
            self.record("output-review")
            self.assertIn("READY", self.cli("check"))

    def studio(self, mode="both", source="box-r1.step"):
        """Minimal synthetic container metadata. Deliberately no actual video or Blender session."""
        def chunk(kind, payload):
            return len(payload).to_bytes(4) + kind + payload + zlib.crc32(kind + payload).to_bytes(4)

        def box(kind, payload):
            return (8 + len(payload)).to_bytes(4) + kind + payload

        if not (self.root / source).exists():
            self.write(source, "synthetic STEP")
        shot = dict(evidence.blender_module("shot").DEFAULTS, output=mode, width=96, height=64,
                    frames=6, fps=24, orbit=180, source=source)
        if source.endswith(".stl"):
            shot["stl_unit"] = "mm"
        files = {"scene.blend": b"BLENDER17-01v0503REND" + b"ENDB" + bytes(28)}
        if mode in ("still", "both"):
            ihdr = (96).to_bytes(4) + (64).to_bytes(4) + bytes([8, 2, 0, 0, 0])
            rgb = zlib.compress(bytes((96 * 3 + 1) * 64))
            files["still.png"] = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
                                  + chunk(b"IDAT", rgb) + chunk(b"IEND", b""))
        if mode in ("animation", "both"):
            tkhd = box(b"tkhd", (96 << 16).to_bytes(4) + (64 << 16).to_bytes(4))
            mdhd = box(b"mdhd", bytes(12) + (24).to_bytes(4) + (6).to_bytes(4))
            stsz = box(b"stsz", bytes(8) + (6).to_bytes(4))
            mdia = box(b"mdia", mdhd + box(b"minf", box(b"stbl", stsz)))
            files["animation.mp4"] = (box(b"ftyp", b"isom") + box(b"moov", box(b"trak", tkhd + mdia))
                                      + box(b"mdat", b"fixture"))
        matrix = [[int(i == j) for i in range(4)] for j in range(4)]
        nodes = [{"name": "wheel", "type": "MESH", "parent": None, "matrix_world": matrix}]
        report = dict(shot=shot, nodes=nodes, blender_version="5.3.1", source=source,
                      source_sha256=hashlib.sha256((self.root / source).read_bytes()).hexdigest(),
                      files={name: hashlib.sha256(data).hexdigest() for name, data in files.items()})
        self.write("render/manifest.json", json.dumps(report))
        for name, data in files.items():
            (self.root / "render" / name).write_bytes(data)
        return report

    def test_render_requires_the_revision_source_and_complete_manifest(self):
        self.write("box-r1.py", "# native source")
        self.init("existing", "render")
        self.record("render", code=2)
        self.studio("still", "box-r2.step")
        self.record("render", code=2)
        report = self.studio("still")
        for changes in [{"source": "../box-r1.step"}, {"source_sha256": "0" * 64},
                        {"blender_version": "4.5.1"}, {"nodes": []}, {"nodes": report["nodes"] * 2},
                        {"nodes": [report["nodes"][0] | {"parent": "wheel"}]},
                        {"nodes": [report["nodes"][0] | {"matrix_world": [[0]]}]},
                        {"files": {}}, {"files": report["files"] | {"../sidecar": "x"}},
                        {"shot": report["shot"] | {"source": "box-r2.step"}},
                        {"shot": report["shot"] | {"width": 120}},
                        {"shot": report["shot"] | {"samples": True}}]:
            with self.subTest(changes=changes):
                self.write("render/manifest.json", json.dumps(report | changes))
                self.record("render", code=2)
        self.write("render/manifest.json", '{"source":"box-r1.step",' + json.dumps(report)[1:])
        self.record("render", code=2)
        self.write("render/manifest.json", json.dumps(report))
        self.record("render")
        self.write("OUTPUT_REVIEW_R1.md", "KARAR: APPROVED\n## render\nscene.blend ve still.png açıldı.")
        self.record("output-review", " SESSION-RENDER ", code=2)
        self.record("output-review")
        self.assertIn("yalnız çıktı", self.cli("check"))
        self.write("box-r1.step", "modified presentation copy")
        self.cli("check", code=2)

    def test_blender_program_is_presentation_only(self):
        self.write("box-r1.step", "direct source")
        for task, output in (("model", "render"), ("review", "render"), ("existing", "views"),
                             ("existing", "measure"), ("existing", "dfm")):
            self.cli("init", "--task", task, "--program", "blender", "--model", "box-r1.step",
                     "--outputs", output, code=2)
        self.cli("init", "--task", "existing", "--program", "blender", "--model", "box-r1.step",
                 "--outputs", "render")
        self.studio("still")
        self.record("render")
        self.assertIn("output-review", self.cli("check", code=1))

    def test_animation_uses_direct_model_and_checks_movie_metadata(self):
        self.write("box-r1.step", "direct source")
        self.cli("init", "--task", "existing", "--program", "build123d", "--model", "box-r1.step",
                 "--outputs", "animation")
        self.studio("animation", "box-r1.stp")
        self.record("animation", code=2)
        report = self.studio("animation")
        for change in [{"frames": 5}, {"fps": 12}, {"height": 72}, {"orbit": 0}]:
            with self.subTest(change=change):
                self.write("render/manifest.json", json.dumps(report | {"shot": report["shot"] | change}))
                self.record("animation", code=2)
        self.write("render/manifest.json", json.dumps(report))
        self.record("animation")
        self.write("OUTPUT_REVIEW_R1.md", "KARAR: APPROVED\n## animation\nscene.blend ve animation.mp4 açıldı.")
        self.record("output-review", "session-animation", code=2)
        self.record("output-review")
        self.cli("check")

    def test_mesh_sources_are_checked_before_render_handoff(self):
        self.write("box-r1.py", "# native source")
        self.init("existing", "render")
        glb = b"glTF" + (2).to_bytes(4, "little") + (24).to_bytes(4, "little") + (4).to_bytes(4, "little")
        fixtures = {"box-r1.glb": glb + b"JSON{}  ", "box-r1.stl": bytes(80) + (1).to_bytes(4, "little") + bytes(50)}
        for name, valid in fixtures.items():
            with self.subTest(source=name):
                (self.root / name).write_bytes(b"not a mesh")
                self.studio("still", name)
                self.record("render", code=2)
                (self.root / name).write_bytes(valid)
                report = self.studio("still", name)
                if name.endswith(".stl"):
                    report["shot"].pop("stl_unit")
                    self.write("render/manifest.json", json.dumps(report))
                    self.record("render", code=2)
                    self.studio("still", name)
                self.record("render")
                self.cli("redo-outputs")

    def test_combined_studio_outputs_require_one_unchanged_bundle_and_independent_review(self):
        self.write("box-r1.py", "# native source")
        self.init("existing", "animation", "render")
        self.studio("still")
        self.record("render", code=2)
        report = self.studio()
        for filename in report["files"]:
            with self.subTest(invalid=filename):
                path = self.root / "render" / filename
                original = path.read_bytes()
                for bad in [b"broken", original[:-1]]:
                    path.write_bytes(bad)
                    hashes = report["files"] | {filename: hashlib.sha256(bad).hexdigest()}
                    self.write("render/manifest.json", json.dumps(report | {"files": hashes}))
                    self.record("render", code=2)
                path.write_bytes(original)
        self.write("render/manifest.json", json.dumps(report))
        self.record("animation", code=2)
        self.record("render")
        self.record("animation")
        self.cli("check", code=1)
        partial = "KARAR: APPROVED\n## render\nscene.blend ve still.png açıldı."
        self.write("OUTPUT_REVIEW_R1.md", partial)
        self.record("output-review", code=2)
        self.write("OUTPUT_REVIEW_R1.md", partial + "\n## animation\nanimation.mp4 incelendi.")
        for actor in ("session-render", "session-animation"):
            self.record("output-review", actor, code=2)
        self.record("output-review")
        self.cli("check")
        for filename in [*report["files"], "manifest.json"]:
            with self.subTest(changed=filename):
                path = self.root / "render" / filename
                original = path.read_bytes()
                path.write_bytes(original + b"\n")
                self.cli("check", code=2)
                path.write_bytes(original)

    def test_step_recomputes_limits_from_source_and_target(self):
        for report in (STEP.replace("±0.1%", "belirtilmedi"), STEP.replace("8 | 8", "8 | 8000"),
                       STEP.replace("0..2 | 0..2", "0..2 | 1..3"), STEP.replace("2 | 2 | 0", "2 | 3 | 0")):
            with self.subTest(report=report), self.assertRaises(ValueError):
                evidence.check_exchange(report)

    def test_existing_design_review_then_dfm_and_drawing(self):
        self.write("box-r1.py", "# source")
        self.init("review", "drawing", "dfm")
        self.write("DESIGN_SPEC.md", SPEC)
        self.record("spec")
        self.measurements()
        self.record("verify")
        self.review_evidence()
        self.record("review")
        dfm = ("| id | kart | kural | ölçülen | kart değeri | sonuç | düzeltme |\n|---|---|---|---|---|---|---|\n"
               "| DFM-01 | test | synthetic | 2 mm | 1 mm | UYGUN | - |")
        self.write("DFM_REVIEW.md", dfm.replace("UYGUN", "KAYNAK YOK"))
        self.record("dfm", code=2)
        self.write("DFM_REVIEW.md", dfm)
        self.record("dfm")
        self.write("box-r1-drawing.pdf", "synthetic drawing")
        drawing = ("| id | resimde | model ölçülen | fark | birim | görünüş | sonuç |\n|---|---|---|---|---|---|---|\n"
                   "| D1 | 2 | 2 | 0 | mm | ön | AYNI |")
        self.write("DRAWING_CHECK.md", drawing.replace("AYNI", "FAZLA"))
        self.record("drawing", code=2)
        self.write("DRAWING_CHECK.md", drawing)
        self.record("drawing")
        self.write("OUTPUT_REVIEW_R1.md", "KARAR: APPROVED\n## dfm\nDFM-01\n## drawing\nD1")
        self.record("output-review")
        self.cli("check")
        self.cli("redo-outputs")
        self.assertIn("dfm", self.cli("check", code=1))
        self.record("dfm", code=2)  # a previous output-review must first be archived

    def test_measurement_needs_values_and_support_for_a_decision(self):
        self.write("box-r1.py", "# source")
        self.init("existing", "measure")
        table = ("| id | nominal | tolerans | ölçülen | birim | sonuç | nasıl ölçüldü |\n"
                 "|---|---|---|---|---|---|---|\n| D1 | 2 | 0 | 3 | mm | GEÇTİ | topology |")
        for invalid in (table, table.replace("3", "ÖLÇÜLEMEDİ"), table.replace("0", "belirtilmedi")):
            self.write("VERIFY_R1.md", invalid)
            self.record("measure", code=2)
        self.write("VERIFY_R1.md", table.replace("GEÇTİ", "KALDI"))
        self.record("measure")
        self.cli("check", code=1)

    def test_new_sections_do_not_change_review_and_missing_listed_views_block(self):
        self.init("model", "views")
        self.model()
        self.measurements()
        self.record("verify")
        self.review_evidence()
        self.record("review")
        self.write("VIEWS.md", "views/box-r1-izo.png\nviews/box-r1-kesit-x2.png")
        self.record("views", code=2)
        (self.root / "views/box-r1-kesit-x2.png").write_bytes(b"invalid image")
        self.record("views", code=2)
        self.write("views/box-r1-kesit-x2.png", "extra section")
        self.record("views")
        self.write("OUTPUT_REVIEW_R1.md", "KARAR: APPROVED\n## views\nchecked both")
        self.record("output-review")
        self.cli("check")
