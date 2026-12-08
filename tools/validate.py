#!/usr/bin/env python3
"""Validate the hand-written sources of turkisi-cad-agent.

Usage: python tools/validate.py     (exit 1 with a readable list on failure)
Standard library only. Shares the frontmatter parser with tools/sync.py.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sync  # noqa: E402

ROOT = sync.ROOT
KEBAB = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
STATUSES = {"stub", "draft", "reviewed"}
MCP_STATUSES = {"stub", "active"}
PROGRAM_FILES = ["PROGRAM.md", "mcp.json", "install-windows.md", "smoke-test.md", "conventions.md",
                 "known-traps.md", "verify.md", "examples/README.md"]
PROGRAM_KEYS = ["name", "title", "status", "route", "units", "skill", "cad_source", "mcp_source", "skill_source", "cli"]
ROUTES = {"mcp", "python", "mcp+python"}
CARD_KEYS = ["id", "title", "domain", "summary", "when_to_use", "keywords", "status", "confidence",
             "sources", "updated"]
DASHES = {chr(0x2014): "em dash", chr(0x2013): "en dash"}
# Generated paths: never checked as hand-written.
GENERATED_DIRS = [".claude", ".agents", ".codex"]
GENERATED_FILES = {"registry.json", ".mcp.json"}
LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)|!\[[^\]]*\]\(([^)\s]+)\)")

errors: list[str] = []


def err(path, msg):
    errors.append(f"{path}: {msg}")


def is_generated(relpath: str) -> bool:
    return relpath in GENERATED_FILES or any(relpath == d or relpath.startswith(d + "/") for d in GENERATED_DIRS)


def load_fm(path: Path):
    try:
        data, _, body = sync.split_frontmatter(sync.read_text(path))
    except ValueError as e:
        err(sync.rel(path), f"frontmatter parse error, {e}")
        return None, ""
    if not data:
        err(sync.rel(path), "missing frontmatter")
        return None, ""
    for k, v in data.items():
        if isinstance(v, str) and (": " in v or " #" in v):
            err(sync.rel(path), f"frontmatter '{k}' contains ': ' or ' #' (unsafe for YAML readers)")
    return data, body


def check_status(path, data, allowed=STATUSES):
    s = data.get("status")
    if s not in allowed:
        err(path, f"status '{s}' not in {sorted(allowed)}")


def validate_skills(counts):
    base = ROOT / "skills"
    for d in sorted(p for p in base.iterdir() if p.is_dir()):
        r = sync.rel(d)
        f = d / "SKILL.md"
        if not f.is_file():
            err(r, "no SKILL.md")
            continue
        data, body = load_fm(f)
        if data is None:
            continue
        counts["skills"].append(data.get("status"))
        if data.get("name") != d.name:
            err(sync.rel(f), f"name '{data.get('name')}' != folder '{d.name}'")
        if not KEBAB.match(d.name):
            err(r, "folder name is not kebab-case")
        desc = data.get("description", "")
        if not desc:
            err(sync.rel(f), "description is empty")
        elif len(desc) > 1024:
            err(sync.rel(f), f"description is {len(desc)} chars (max 1024)")
        lines = body.count("\n")
        if lines > 500:
            err(sync.rel(f), f"body is {lines} lines (max 500)")
        check_status(sync.rel(f), data)


def validate_knowledge(counts):
    for f in sync.knowledge_cards():
        r = sync.rel(f)
        data, _ = load_fm(f)
        if data is None:
            continue
        counts["knowledge"].append(data.get("status"))
        for k in CARD_KEYS:
            if k not in data:
                err(r, f"missing frontmatter key '{k}'")
        if data.get("id") != f.stem:
            err(r, f"id '{data.get('id')}' != file name '{f.stem}'")
        if data.get("domain") != f.parent.name:
            err(r, f"domain '{data.get('domain')}' != folder '{f.parent.name}'")
        for k in ("keywords", "sources"):
            if k in data and not isinstance(data[k], list):
                err(r, f"'{k}' must be an inline list [a, b]")
        check_status(r, data)


def validate_programs(counts):
    for d in sorted(p for p in (ROOT / "programs").iterdir() if p.is_dir()):
        r = sync.rel(d)
        for name in PROGRAM_FILES:
            if not (d / name).is_file():
                err(r, f"missing {name}")
        if (d / "PROGRAM.md").is_file():
            data, _ = load_fm(d / "PROGRAM.md")
            if data is not None:
                counts["programs"].append(data.get("status"))
                for k in PROGRAM_KEYS:
                    if not data.get(k):
                        err(f"{r}/PROGRAM.md", f"missing frontmatter key '{k}'")
                if data.get("name") != d.name:
                    err(f"{r}/PROGRAM.md", f"name '{data.get('name')}' != folder '{d.name}'")
                if data.get("route") not in ROUTES:
                    err(f"{r}/PROGRAM.md", f"route '{data.get('route')}' not in {sorted(ROUTES)}")
                if data.get("skill") and not (ROOT / "skills" / data["skill"] / "SKILL.md").is_file():
                    err(f"{r}/PROGRAM.md", f"skill '{data.get('skill')}' does not exist")
                check_status(f"{r}/PROGRAM.md", data)
        mp = d / "mcp.json"
        if mp.is_file():
            try:
                m = json.loads(sync.read_text(mp))
            except json.JSONDecodeError as e:
                err(f"{r}/mcp.json", f"invalid JSON, {e}")
                continue
            for k in ("name", "status", "transport", "source", "note"):
                if k not in m:
                    err(f"{r}/mcp.json", f"missing key '{k}'")
            if m.get("status") not in MCP_STATUSES:
                err(f"{r}/mcp.json", f"status '{m.get('status')}' not in {sorted(MCP_STATUSES)}")
            if m.get("transport") not in ("stdio", "http", None):
                err(f"{r}/mcp.json", f"transport '{m.get('transport')}' not in [stdio, http]")
            if not isinstance(m.get("env", []), list):
                err(f"{r}/mcp.json", "env must be a list of variable names")
            if m.get("status") == "active":
                counts["mcp_active"] += 1
                if m.get("transport") == "stdio" and not m.get("command"):
                    err(f"{r}/mcp.json", "active stdio server needs 'command'")
                if m.get("transport") == "http" and not m.get("url"):
                    err(f"{r}/mcp.json", "active http server needs 'url'")
                if m.get("transport") is None:
                    err(f"{r}/mcp.json", "active server needs 'transport'")


def validate_agents(counts):
    for f in sync.agent_files():
        r = sync.rel(f)
        data, _ = load_fm(f)
        if data is None:
            continue
        counts["agents"].append(data.get("status"))
        if data.get("name") != f.stem:
            err(r, f"name '{data.get('name')}' != file name '{f.stem}'")
        if not data.get("description"):
            err(r, "description is empty")
        check_status(r, data)


def validate_agents_md():
    f = ROOT / "AGENTS.md"
    if not f.is_file():
        err("AGENTS.md", "missing")
        return
    text = sync.read_text(f)
    lines = text.count("\n")
    size = len(text.encode("utf-8"))
    if lines > 150:
        err("AGENTS.md", f"{lines} lines (max 150)")
    if size > 16 * 1024:
        err("AGENTS.md", f"{size} bytes (max 16 KB)")


def hand_written_md():
    for p in sorted(ROOT.rglob("*.md")):
        r = sync.rel(p)
        if r.startswith(".git/") or is_generated(r):
            continue
        yield p, r


def strip_code(text: str) -> str:
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    return re.sub(r"`[^`\n]*`", "", text)


def validate_links_and_dashes():
    for p, r in hand_written_md():
        text = sync.read_text(p)
        for ch, name in DASHES.items():
            if ch in text:
                line = text[: text.index(ch)].count("\n") + 1
                err(r, f"contains {name} (first on line {line})")
        for m in LINK.finditer(strip_code(text)):
            target = m.group(1) or m.group(2)
            if re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I) or target.startswith("#"):
                continue
            path = target.split("#", 1)[0]
            if not path:
                continue
            if not (p.parent / path).resolve().exists():
                err(r, f"broken relative link '{target}'")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    counts = {"programs": [], "skills": [], "agents": [], "knowledge": [], "mcp_active": 0}
    validate_programs(counts)
    validate_skills(counts)
    validate_agents(counts)
    validate_knowledge(counts)
    validate_agents_md()
    validate_links_and_dashes()

    print("validate: counts per layer")
    for layer in ("programs", "skills", "agents", "knowledge"):
        st = counts[layer]
        print(f"  {layer:<10} {len(st):>3} total, {st.count('stub'):>3} stub")
    print(f"  mcp servers active: {counts['mcp_active']}")
    if errors:
        print(f"validate: FAILED ({len(errors)} problems)")
        for e in errors:
            print(f"  - {e}")
        return 1
    print("validate: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
