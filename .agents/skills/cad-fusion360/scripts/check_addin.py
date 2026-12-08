#!/usr/bin/env python3
"""Check that the Fusion360MCP add-in answers on its TCP port. Read-only.

Usage:  python check_addin.py [--host localhost] [--port 9876]

Sends one newline-delimited JSON ping, {"type": "ping", "params": {}}, the
same message fusion360-mcp-server sends (source: faust-machines/
fusion360-mcp-server, src/fusion360_mcp/connection.py). The add-in answers
ping without touching the Fusion API (addon/server/event_bridge.py).
Defaults follow FUSION_MCP_HOST / FUSION_MCP_PORT like the server does.
Standard library only. Exit code 0 = add-in answered, 1 = it did not.
"""
from __future__ import annotations

import argparse
import json
import os
import socket
import sys


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--host", default=os.environ.get("FUSION_MCP_HOST", "localhost"))
    ap.add_argument("--port", type=int, default=int(os.environ.get("FUSION_MCP_PORT", "9876")))
    ap.add_argument("--timeout", type=float, default=5.0)
    a = ap.parse_args()

    try:
        s = socket.create_connection((a.host, a.port), timeout=a.timeout)
    except (ConnectionRefusedError, socket.timeout):
        # Windows retries a refused localhost connect for about 2 s, so a
        # closed port can also show up here as a timeout.
        print(f"FAIL: nothing answers on {a.host}:{a.port}.")
        print("      Is Fusion open and the add-in running? Shift+S > Add-Ins > Fusion360MCP > Run")
        return 1
    except OSError as e:
        print(f"FAIL: {a.host}:{a.port}: {e}")
        return 1

    try:
        with s:
            s.sendall((json.dumps({"type": "ping", "params": {}}) + "\n").encode("utf-8"))
            buf = b""
            while b"\n" not in buf:
                chunk = s.recv(65536)
                if not chunk:
                    break
                buf += chunk
    except socket.timeout:
        print(f"FAIL: {a.host}:{a.port} accepted but did not answer within {a.timeout} s.")
        print("      Fusion may be busy (open dialog). Close dialogs and try again.")
        return 1
    except OSError as e:
        print(f"FAIL: {a.host}:{a.port}: {e}")
        return 1

    line = buf.split(b"\n", 1)[0].decode("utf-8", errors="replace")
    try:
        reply = json.loads(line)
    except json.JSONDecodeError:
        print(f"FAIL: port {a.port} answered, but not with JSON: {line[:200]!r}")
        print("      Another program may be using this port.")
        return 1
    print(f"reply: {json.dumps(reply)}")
    result = reply.get("result") if isinstance(reply, dict) else None
    if isinstance(result, dict) and result.get("status") == "pong":
        print("OK: Fusion360MCP add-in answered ping.")
        return 0
    print("FAIL: unexpected reply (expected result.status == 'pong').")
    return 1


if __name__ == "__main__":
    sys.exit(main())
