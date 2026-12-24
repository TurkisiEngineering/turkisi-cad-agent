"""Assert that everyday CAD planning and registry generation never traverse the optional module."""
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]

PROBE = r"""
import os, runpy, sys
from pathlib import Path

base = os.path.normcase(os.path.abspath("blender"))
def audit(event, args):
    if event in ("open", "os.listdir", "os.scandir") and isinstance(args[0], (str, bytes)):
        path = os.path.normcase(os.path.abspath(os.fsdecode(args[0])))
        if path == base or path.startswith(base + os.sep):
            raise AssertionError("Unexpected Blender access: " + path)
sys.addaudithook(audit)
sys.path.insert(0, "tools")
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name="__main__")
"""


class OptionalContext(unittest.TestCase):
    def test_cold_cad(self):
        for cmd in ("tools/workflow.py plan --task existing --outputs measure step views",
                    "tools/workflow.py plan --task review --outputs drawing",
                    "tools/workflow.py plan --task model --outputs dfm", "tools/sync.py --check"):
            with self.subTest(command=cmd):
                result = subprocess.run([sys.executable, "-c", PROBE, *cmd.split()], cwd=ROOT,
                                        capture_output=True, encoding="utf-8", errors="replace")
                self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
                self.assertNotIn("blender/", result.stdout.lower())

    def test_no_eager_registration(self):
        for name in (".mcp.json", ".agents/mcp_config.json", ".codex/config.toml", "registry.json"):
            self.assertNotIn("blender", (ROOT / name).read_text(encoding="utf-8").lower())
        for folder in (".claude/skills", ".agents/skills"):
            self.assertFalse(any("blender" in f.name for f in (ROOT / folder).iterdir()))

    def test_presentations_have_explicit_entry(self):
        for output in ("render", "animation"):
            result = subprocess.check_output([sys.executable, "tools/workflow.py", "plan",
                                              "--task", "existing", "--outputs", output], cwd=ROOT)
            self.assertIn(b"blender/INDEX.md", result)
            self.assertIn(b"output-review", result)
