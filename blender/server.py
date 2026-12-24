"""Local, opt-in MCP tools for prepared Blender shots. Python 3.11+."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
REGISTRATION = HERE / "programs" / "blender" / "mcp.json"


def active():
    config = json.loads(REGISTRATION.read_text(encoding="utf-8"))
    return (config.get("name") == "blender" and config.get("status") == "active"
            and config.get("transport") == "stdio")


def linked(info):
    return (stat.S_ISLNK(info.st_mode)
            or bool(getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT))


def snapshot(root, temp, name, extensions):
    # Validate the leaf before opening it, including Windows devices and NTFS streams.
    if (not isinstance(name, str) or not re.fullmatch(r"\w[\w .-]{0,119}", name)
            or name.partition(".")[0].rstrip().upper() in {"CON", "PRN", "AUX", "NUL"}
            or re.match(r"^(COM|LPT)[0-9¹²³] *\.", name, re.I)
            or Path(name).suffix.lower() not in extensions):
        raise ValueError("Invalid input name")
    path = root / name
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or linked(info):
        raise ValueError("Expected a regular, unlinked file")
    target = temp / name
    with path.open("rb") as src:
        if not os.path.samestat(info, os.fstat(src.fileno())):
            raise ValueError("Input changed")
        with target.open("xb") as dst:
            shutil.copyfileobj(src, dst)
    return target


def label(value):
    # Do not echo paths or control characters embedded in imported labels.
    if isinstance(value, str) and value.isprintable() and not re.search(r"[/\\:]", value):
        return value[:128]
    return None


def execute(root, job, inspect):
    """Serialize calls across clients and processes using the same workspace."""
    if not active() or linked(root.lstat()) or root.resolve(strict=True) != root:
        raise ValueError("Inactive registration or invalid workspace")
    lock = root / ".blender-mcp.busy"
    lock.mkdir()
    try:
        # Pass private copies to the CLI so validation and import see the same files.
        with tempfile.TemporaryDirectory(dir=root) as tmp:
            temp = Path(tmp)
            shot = snapshot(root, temp, job, {".json"})
            source = json.loads(shot.read_text(encoding="utf-8-sig"))["source"]
            snapshot(root, temp, source, {".glb", ".stl"})
            batch = Path(tempfile.mkdtemp(dir=root, prefix="blender-"))
            output = batch / ("inspect" if inspect else "render")
            command = [sys.executable, str(HERE / "run.py"), str(shot), "--out", str(output)]
            if inspect:
                command.append("--inspect")
            # A child process must never read the MCP stream or write to stdout.
            subprocess.run(command, check=True, cwd=HERE, stdin=subprocess.DEVNULL,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            report = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
            result = {"directory": output.relative_to(root).as_posix(),
                      "source_sha256": report["source_sha256"], "files": report["files"]}
            if inspect:
                result["nodes"] = [{"name": label(n["name"]), "parent": label(n["parent"]),
                                    "type": n["type"]} for n in report["nodes"]]
            return result
    finally:
        lock.rmdir()


def create_server(root):
    from anyio import to_thread
    from mcp.server.fastmcp import FastMCP

    class ShotServer(FastMCP):
        async def call_tool(self, name, arguments):
            # Reject unknown arguments instead of letting the SDK silently ignore them.
            if (not isinstance(arguments, dict) or set(arguments) != {"job"}
                    or not isinstance(arguments["job"], str)):
                raise ValueError("Only a job filename is accepted")
            return await super().call_tool(name, arguments)

    server = ShotServer("blender", log_level="WARNING")

    async def submit(job, inspect):
        try:
            return await to_thread.run_sync(execute, root, job, inspect)
        except FileExistsError:
            raise ValueError("Workspace busy. Wait for the current job to finish.") from None
        except Exception:
            # Filesystem errors and subprocess exceptions can contain private paths.
            raise ValueError("Check the shot, work directory, Blender and local logs.") from None

    @server.tool()
    async def inspect_shot(job: str) -> dict[str, object]:
        """Import a prepared JSON shot and list its assembly nodes as untrusted labels."""
        return await submit(job, True)

    @server.tool()
    async def render_shot(job: str) -> dict[str, object]:
        """Render a prepared JSON shot to a fresh folder and return output hashes."""
        return await submit(job, False)

    return server


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", required=True, type=Path, help="Existing local job directory")
    args = parser.parse_args()
    if not active():
        parser.error("Local Blender MCP registration is inactive")
    if (str(args.workspace).startswith(("//", "\\\\")) or not args.workspace.is_dir()
            or linked(args.workspace.lstat())):
        parser.error("An existing job directory is required")
    create_server(args.workspace.resolve(strict=True)).run(transport="stdio")
