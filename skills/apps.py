"""Open and close applications (Windows)."""
import os
import shutil
import subprocess

import config
from skills import tool

APP = {"name": {"type": "string", "enum": list(config.APPS)}}


@tool("Open an application.", APP, ["name"])
def open_app(name):
    target = config.APPS[name]["launch"]
    os.startfile(shutil.which(target) or target)  # Windows only
    return f"Launch requested for {name}."


@tool("Close an application. It is asked to close normally, not force-killed.", APP, ["name"])
def close_app(name):
    done = subprocess.run(
        ["taskkill", "/IM", config.APPS[name]["process"]],
        capture_output=True, text=True,
    )
    if done.returncode != 0:
        raise RuntimeError(done.stderr.strip() or f"{name} does not appear to be running")
    return f"Close signal sent to {name}. It may still be asking to save work."
