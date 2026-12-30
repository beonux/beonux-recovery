# SPDX-License-Identifier: MIT
"""Run a shell program of this repository with stand-ins for programs of the system."""
import os
import shutil
import subprocess
from pathlib import Path

# A test never touches the firmware of the computer it runs on.
NO_FIRMWARE = {"BEONUX_EFIVARS": "/nowhere"}
CLI = Path(__file__).resolve().parents[1] / "bin" / "beonux-recovery"


def folder_of(folder: Path, alone: bool = False, **programs: str) -> str:
    """A search path that finds these programs first. `alone` leaves only bash behind them."""
    folder.mkdir(parents=True)
    for name, body in programs.items():
        path = folder / name
        path.write_text(f"#!/bin/sh\n{body}\n", encoding="utf-8")
        path.chmod(0o755)
    if alone:
        (folder / "bash").symlink_to(str(shutil.which("bash")))
    return str(folder) if alone else f"{folder}:{os.environ['PATH']}"


def run(*words: str, typed: str = "", script: Path = CLI, **more: str) -> subprocess.CompletedProcess[str]:
    """Run the program, with what a person types and what the system tells it."""
    return subprocess.run(["bash", str(script), *words], input=typed, capture_output=True, text=True,
                          env=os.environ | NO_FIRMWARE | more, check=False)
