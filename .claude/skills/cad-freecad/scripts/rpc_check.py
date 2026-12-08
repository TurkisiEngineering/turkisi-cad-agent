#!/usr/bin/env python3
"""rpc_check.py: check from outside FreeCAD that the FreeCADMCP XML-RPC server answers.

Usage:  python skills/cad-freecad/scripts/rpc_check.py [--host 127.0.0.1] [--port 9875]

Standard library only. Same check as the one-liner in freecad-mcp docs/installation.md
("Verify the connection on Windows"): connect with a 5 s timeout, call ping() (should be
True) and get_rpc_status(). Default address 127.0.0.1:9875 is from the same document.
Exit code 0 when ping() returns True, 1 otherwise.

Status: draft. Only the "cannot connect" path was run (FreeCAD was not installed).
If the addon has an auth token set, this plain check is not enough (see docs/configuration.md);
this hub keeps the server on localhost without a token.
"""
from __future__ import annotations

import argparse
import socket
import sys
import xmlrpc.client


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=9875)
    a = ap.parse_args()
    url = f"http://{a.host}:{a.port}"
    socket.setdefaulttimeout(5)
    s = xmlrpc.client.ServerProxy(url)
    try:
        ok = s.ping()
    except (ConnectionError, OSError) as e:
        print(f"{url}: cannot connect ({e}).")
        print("Is FreeCAD open and was 'Start RPC Server' pressed in the MCP Addon workbench?")
        return 1
    except xmlrpc.client.Fault as e:
        print(f"{url}: something answers but ping() failed ({e}). Another program may use the port.")
        return 1
    print(f"ping: {ok}")
    try:
        print("get_rpc_status:", s.get_rpc_status())
    except Exception as e:  # report, do not hide
        print(f"get_rpc_status failed: {e}")
    return 0 if ok is True else 1


if __name__ == "__main__":
    sys.exit(main())
