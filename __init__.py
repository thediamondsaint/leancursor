"""Opt-in Hermes scaffold. No capture, click, typing, or messages."""
from __future__ import annotations
import json
import os
from pathlib import Path
import subprocess
import sys

SCHEMA = {
    "name": "leancursor_taskbar_status",
    "description": "Check whether the primary Windows taskbar is inspectable without taking any image.",
    "parameters": {"type": "object", "properties": {}, "additionalProperties": False},
}

def taskbar_status(args=None, **_context):
    if args:
        return json.dumps({"ok": False, "reason": "This tool takes no arguments."})
    if sys.platform != "win32":
        return json.dumps({"ok": False, "reason": "Windows host required."})
    root = Path(os.environ.get("SystemRoot", r"C:\Windows"))
    ps = root / "System32" / "WindowsPowerShell" / "v1.0" / "powershell.exe"
    script = Path(__file__).resolve().parent / "tools" / "Get-LeanCursorTaskbar.ps1"
    if not ps.is_file() or not script.is_file():
        return json.dumps({"ok": False, "reason": "Local probe dependencies unavailable."})
    try:
        result = subprocess.run(
            [str(ps), "-NoProfile", "-NonInteractive", "-File", str(script), "-InspectOnly"],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=8,
            check=False, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        if result.returncode:
            reason = "Taskbar is locked or not visible." if "lock screen" in result.stderr.lower() else "Taskbar not inspectable."
            return json.dumps({"ok": False, "reason": reason})
        data = json.loads(result.stdout)
        if data.get("scope") != "primary_taskbar" or data.get("output") is not None or data.get("bytes") != 0:
            return json.dumps({"ok": False, "reason": "Unexpected probe response."})
        return json.dumps({"ok": True, "scope": "primary_taskbar", "image_taken": False,
                           "width": data["capture_width"], "height": data["capture_height"]})
    except (OSError, ValueError, KeyError, subprocess.TimeoutExpired):
        return json.dumps({"ok": False, "reason": "Local taskbar probe failed."})

def register(ctx):
    ctx.register_tool(name=SCHEMA["name"], toolset="leancursor", schema=SCHEMA, handler=taskbar_status)

