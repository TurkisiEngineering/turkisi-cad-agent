#!/usr/bin/env python3
"""build123d MCP smoke test (standard library only).

Starts `uv tool run --python 3.12 build123d-mcp@latest` over stdio, does the MCP handshake,
lists the tools, builds a 40 x 30 x 10 mm block with a D8 through hole with `execute`, then
checks the result with `measure` and `validate` against numbers computed here.

Usage:
    python mcp_smoke.py                                  # default server command
    python mcp_smoke.py --server "uv tool run --python 3.12 build123d-mcp@latest"

Exit code 0 = PASS, 1 = FAIL. Writes no files and changes no configuration.
Tried on build123d-mcp 0.3.91 (build123d 0.13.0), Windows 11 Pro, Python 3.12, 2026-12-09.
"""
from __future__ import annotations

import argparse
import json
import math
import shlex
import subprocess
import sys
import tempfile

DEFAULT_SERVER = "uv tool run --python 3.12 build123d-mcp@latest"
CORE_TOOLS = {"execute", "measure", "validate", "export", "reset"}
L, W, T, D = 40.0, 30.0, 10.0, 8.0
EXPECTED_VOLUME = L * W * T - math.pi * (D / 2) ** 2 * T  # 11497.345 mm3
EXPECTED_FACES = 7  # 6 box faces + 1 cylinder face
REL_TOL = 1e-4  # 0.01 %
BBOX_TOL = 1e-3  # mm

# Box and Cylinder are both centred on the origin, so the cylinder (height T) goes through.
CODE = f"""from build123d import *
part = Box({L}, {W}, {T}) - Cylinder({D / 2}, {T})
show(part, "part")
"""


class Server:
    def __init__(self, cmd: list[str]):
        # stderr goes to a temp file: an undrained stderr pipe can fill up and hang the server.
        self.err = tempfile.TemporaryFile(mode="w+", encoding="utf-8")
        self.p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=self.err, text=True, encoding="utf-8")
        self.n = 0

    def stderr_tail(self) -> str:
        self.err.seek(0)
        return self.err.read()[-500:]

    def request(self, method: str, params: dict | None = None) -> dict:
        self.n += 1
        self._send({"jsonrpc": "2.0", "id": self.n, "method": method, "params": params or {}})
        while True:
            line = self.p.stdout.readline()
            if not line:
                raise RuntimeError("server closed: " + self.stderr_tail())
            msg = json.loads(line)
            if msg.get("id") == self.n:
                if "error" in msg:
                    raise RuntimeError(f"{method}: {msg['error']}")
                return msg["result"]

    def notify(self, method: str) -> None:
        self._send({"jsonrpc": "2.0", "method": method})

    def tool(self, name: str, args: dict) -> tuple[bool, str]:
        r = self.request("tools/call", {"name": name, "arguments": args})
        text = r["content"][0]["text"] if r.get("content") else ""
        # execute() reports Python errors as normal text that starts with "Error:".
        return bool(r.get("isError")) or text.startswith("Error"), text

    def _send(self, msg: dict) -> None:
        self.p.stdin.write(json.dumps(msg) + "\n")
        self.p.stdin.flush()

    def close(self) -> None:
        try:
            self.p.stdin.close()
            self.p.wait(timeout=30)
        except Exception:
            self.p.kill()
        self.err.close()


def json_part(text: str) -> dict:
    """validate() prints a verdict line before the JSON; measure() prints JSON only."""
    return json.loads(text[text.index("{"):])


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--server", default=DEFAULT_SERVER, help="command that starts the MCP server")
    a = ap.parse_args()
    cmd = shlex.split(a.server, posix=True)
    fails: list[str] = []
    try:
        s = Server(cmd)
    except FileNotFoundError:
        print(f"FAIL: '{cmd[0]}' not found. Install uv or pass --server with the full command.")
        return 1
    try:
        init = s.request("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                        "clientInfo": {"name": "turkisi-smoke", "version": "1"}})
        info = init.get("serverInfo", {})
        print(f"server: {info.get('name')} {info.get('version')}, protocol {init.get('protocolVersion')}")
        s.notify("notifications/initialized")
        names = {t["name"] for t in s.request("tools/list")["tools"]}
        print(f"tools ({len(names)}):", ", ".join(sorted(names)))
        if not CORE_TOOLS <= names:
            raise RuntimeError(f"missing tools: {sorted(CORE_TOOLS - names)}")
        err, text = s.tool("version", {}) if "version" in names else (True, "")
        if not err:
            print("version:", ", ".join(x.strip() for x in text.splitlines()[:2]))

        s.tool("reset", {})
        err, text = s.tool("execute", {"code": CODE})
        if err:
            raise RuntimeError("execute failed: " + text[:300])

        err, text = s.tool("measure", {"object_name": "part"})
        if err:
            raise RuntimeError("measure failed: " + text[:300])
        m = json_part(text)
        vol = m["volume"]
        bb = m["bbox"]
        size = [bb["xsize"], bb["ysize"], bb["zsize"]]
        faces = m["topology"]["faces"]
        cyl = [f for f in m.get("face_inventory", []) if f.get("type") == "Cylinder"]
        dev = abs(vol - EXPECTED_VOLUME) / EXPECTED_VOLUME
        print(f"volume: measured {vol:.3f} mm3, expected {EXPECTED_VOLUME:.3f} mm3, diff {dev * 100:.4f} %")
        print(f"bbox size: {size} mm, faces: {faces} (expected {EXPECTED_FACES})")
        if dev > REL_TOL:
            fails.append("volume off")
        if any(abs(got - want) > BBOX_TOL for got, want in zip(size, (L, W, T))):
            fails.append("bbox off")
        if faces != EXPECTED_FACES:
            fails.append("face count off")
        if len(cyl) != 1:
            fails.append(f"expected 1 cylinder face, got {len(cyl)}")
        else:
            print(f"hole: diameter {cyl[0]['diameter']:.3f} mm, axis {cyl[0].get('axis')}")
            if abs(cyl[0]["diameter"] - D) > 1e-6:
                fails.append("hole diameter off")

        err, text = s.tool("validate", {"object_name": "part"})
        if err:
            raise RuntimeError("validate failed: " + text[:300])
        v = json_part(text)
        print(f"validate: {text.splitlines()[0]}, n_solids {v['n_solids']}, brep_valid {v['brep_valid']}")
        if not v["passes_gate"] or v["n_solids"] != 1:
            fails.append("validity gate failed or not one solid")
    except Exception as e:  # noqa: BLE001
        fails.append(str(e))
    finally:
        s.close()
    if fails:
        print("FAIL:", "; ".join(fails))
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
