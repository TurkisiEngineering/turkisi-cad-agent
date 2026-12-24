"""Unit tests via unittest. Run python -m blender.tests.test_mcp for the live SDK test."""
import asyncio
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from blender import server


class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory(dir=server.HERE / "tests")
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        self.job = self.root / "shot.json"
        self.job.write_text('{"source":"model.glb"}', encoding="utf-8")
        self.source = self.root / "model.glb"
        self.source.write_bytes(b"fixture")

    def test_registration_gate(self):
        self.assertTrue(server.active())
        disabled = self.root / "disabled.json"
        disabled.write_text('{"status":"stub","name":"blender","transport":"stdio"}')
        with patch.object(server, "REGISTRATION", disabled):
            with self.assertRaises(ValueError):
                server.execute(self.root, self.job.name, True)

    def test_reject_job_and_source_escapes_before_launch(self):
        with patch.object(server.subprocess, "run") as launch:
            for name in ("../job.json", "sub/shot.json", "sub\\shot.json", "C:job.json",
                         "//host/job.json", "CON.json", "Lpt1.json", ".env", str(self.job)):
                with self.subTest(name=name), self.assertRaises(ValueError):
                    server.execute(self.root, name, True)
            for source in ("../model.glb", "X:model.glb", "model.glb:alt.glb",
                           "model.step", "script.py", "model.blend"):
                self.job.write_text(json.dumps({"source": source}))
                with self.subTest(source=source), self.assertRaises(ValueError):
                    server.execute(self.root, self.job.name, False)
            launch.assert_not_called()
        self.assertEqual(set(self.root.iterdir()), {self.job, self.source})

    def test_reject_links(self):
        (self.root / "other.glb").hardlink_to(self.source)
        with self.assertRaises(ValueError):
            server.execute(self.root, self.job.name, True)
        if os.name != "nt":
            link = self.root / "alias.json"
            link.symlink_to(self.job)
            with self.assertRaises(ValueError):
                server.execute(self.root, link.name, True)
        # Windows can require elevated privileges to create a symbolic link.
        self.assertTrue(server.linked(os.stat_result([stat.S_IFLNK] + [0] * 9)))
        # POSIX TemporaryDirectory cleanup also calls samestat. Limit the
        # simulated replacement race to the input copy itself.
        with TemporaryDirectory(dir=self.root) as folder:
            with patch.object(server.os.path, "samestat", return_value=False):
                with self.assertRaisesRegex(ValueError, "Input changed"):
                    server.snapshot(self.root, Path(folder), self.job.name, {".json"})
            self.assertFalse(list(Path(folder).iterdir()))

    def test_private_copy_no_overwrite_and_no_interleaved_calls(self):
        def launch(command, **kwargs):
            self.assertEqual(command[:2], [sys.executable, str(server.HERE / "run.py")])
            for stream in ("stdin", "stdout", "stderr"):
                self.assertEqual(kwargs[stream], subprocess.DEVNULL)
            shot = Path(command[2])
            self.assertNotEqual(shot, self.job)
            self.assertEqual(shot.with_name(self.source.name).read_bytes(), self.source.read_bytes())
            with self.assertRaises(FileExistsError):
                server.execute(self.root, self.job.name, False)
            output = Path(command[4])
            output.mkdir(exist_ok=False)
            report = {"nodes": [{"name": "a/b", "parent": None, "type": "MESH"}],
                      "source_sha256": "example", "files": {}}
            (output / "manifest.json").write_text(json.dumps(report))

        with patch.object(server.subprocess, "run", side_effect=launch):
            first = server.execute(self.root, self.job.name, True)
            second = server.execute(self.root, self.job.name, True)
        self.assertNotEqual(first["directory"], second["directory"])
        self.assertTrue((self.root / first["directory"] / "manifest.json").is_file())
        self.assertIsNone(first["nodes"][0]["name"])
        self.assertFalse((self.root / ".blender-mcp.busy").exists())


class LiveSession(unittest.TestCase):
    """Explicit integration test, run separately from the dependency-free suite."""

    def test_inspect_and_render(self):
        asyncio.run(self._inspect_and_render())

    async def _inspect_and_render(self):
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client

        output_root = server.HERE.parent / "out"
        output_root.mkdir(exist_ok=True)
        folder = TemporaryDirectory(dir=output_root)
        self.addCleanup(folder.cleanup)
        root = Path(folder.name).resolve()
        model = root / "drive.glb"
        shutil.copyfile(server.HERE / "examples" / model.name, model)
        job = {"source": model.name, "width": 160, "height": 120, "samples": 2, "frames": 2}
        (root / "shot.json").write_text(json.dumps(job))
        env = {k: os.environ[k] for k in ("BLENDER_BIN", "ProgramFiles") if k in os.environ}
        params = StdioServerParameters(command=sys.executable, env=env,
                                       args=[str(server.HERE / "server.py"), "--workspace", str(root)])
        async with stdio_client(params) as streams, ClientSession(*streams) as client:
            await client.initialize()
            tools = (await client.list_tools()).tools
            self.assertEqual({t.name for t in tools}, {"inspect_shot", "render_shot"})
            for args in [{"job": "../escape.json"}, {"job": "shot.json", "out": "other"}]:
                result = await client.call_tool("render_shot", args)
                self.assertTrue(result.isError)
                self.assertNotIn(str(root), str(result.content))
            for tool in ("inspect_shot", "render_shot"):
                result = await client.call_tool(tool, {"job": "shot.json"})
                self.assertFalse(result.isError, result.content)
                data = result.structuredContent
                self.assertNotIn(str(root), str(data))
                self.assertEqual(data["source_sha256"], hashlib.sha256(model.read_bytes()).hexdigest())
                output = (root / data["directory"]).resolve(strict=True)
                self.assertIn(root, output.parents)
                self.assertTrue((output / "manifest.json").is_file())
                if tool == "inspect_shot":
                    parents = {n["name"]: n["parent"] for n in data["nodes"]}
                    self.assertIsNone(parents["Drive"])
                    self.assertEqual(parents["InputWheel"], "Drive")
                    self.assertEqual(parents["OutputWheel"], "Drive")
                    self.assertFalse(data["files"])
                else:
                    self.assertEqual(set(data["files"]), {"scene.blend", "still.png"})
                    for name, digest in data["files"].items():
                        self.assertEqual(digest, hashlib.sha256((output / name).read_bytes()).hexdigest())


def load_tests(loader, tests, pattern):
    return loader.loadTestsFromTestCase(LiveSession if __name__ == "__main__" else WorkspaceTests)


if __name__ == "__main__":
    unittest.main(verbosity=2)
