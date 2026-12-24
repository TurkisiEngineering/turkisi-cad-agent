from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]


class Docs(unittest.TestCase):
    def test_local_links(self):
        for doc in ROOT.rglob("*.md"):
            text = doc.read_text(encoding="utf-8")
            for target in re.findall(r"\]\(([^ )]+)\)", text):
                if target.startswith(("https://", "#")):
                    continue
                with self.subTest(source=doc.name, target=target):
                    self.assertTrue((doc.parent / target.split("#")[0]).is_file())

    def test_module_entry(self):
        skill = ROOT / "skills/studio/SKILL.md"
        self.assertTrue(skill.read_text(encoding="utf-8").startswith("---\nname: studio\ndescription: "))
        self.assertIn("skill: studio", (ROOT / "programs/blender/PROGRAM.md").read_text(encoding="utf-8"))
