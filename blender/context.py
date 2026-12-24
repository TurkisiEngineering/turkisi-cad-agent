"""Return just the requested reference documents. No search over other directories."""
import argparse
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent


def topics():
    index = (ROOT / "INDEX.md").read_text(encoding="utf-8")
    return dict(re.findall(r"^\| ([a-z]+) \|[^\n]+\]\((docs/[a-z]+\.md)\)", index, re.M))


def selected(names):
    table = topics()
    for path in ["skills/studio/SKILL.md", *(table[n] for n in dict.fromkeys(names))]:
        yield path, (ROOT / path).read_text(encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("topics", nargs="+", choices=topics())
    sys.stdout.reconfigure(encoding="utf-8")
    for name, body in selected(parser.parse_args().topics):
        print(f"## blender/{name}\n\n{body}")
