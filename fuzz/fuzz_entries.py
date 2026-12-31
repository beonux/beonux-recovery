#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau and Beonux contributors
# SPDX-License-Identifier: MIT OR Apache-2.0
"""ClusterFuzzLite: any names on the disk and any words behind the command, given to the real program.

Whatever comes, `rollback` ends with 0 or 1, touches nothing but its settings
file, and names a system there that is on the disk. Without `--slot` that one
has passed its trial.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HOME = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[1]))
TRIED = re.compile(r"\+\d+(-\d+)?\.efi$")


def fits_a_folder(line: str) -> bool:
    """Whether a file can have this name."""
    return line not in ("", ".", "..") and not set(line) & {"/", "\0"} and len(line.encode()) < 200


def names_in(data: bytes) -> list[str]:
    """The lines of the input that can be names of files."""
    return list(filter(fits_a_folder, data.decode("utf-8", errors="ignore").split("\n")))[:8]


def ending_of(disk: Path, words: list[str]) -> int:
    """How `rollback` ends on this disk. The library of the fuzzer belongs to this program and not to Bash."""
    clean = {key: value for key, value in os.environ.items() if not key.startswith("LD_")}
    clean["BEONUX_EFIVARS"] = str(disk / "none")
    call = ["bash", str(HOME / "bin/beonux-recovery"), "--efi", str(disk), "rollback", *words]
    return subprocess.run(call, env=clean, capture_output=True, stdin=subprocess.DEVNULL, timeout=20).returncode


def chosen_in(settings: Path) -> str:
    """The system that starts from now on. It is named once, in a file of four lines."""
    lines = settings.read_text(encoding="utf-8").splitlines()
    chosen = [line.removeprefix("default ") for line in lines if line.startswith("default ")]
    assert (len(lines), len(chosen)) == (4, 1), lines
    return chosen[0]


def disk_with(folder: str, names: list[str]) -> Path:
    """A start partition with these systems on it."""
    systems = Path(folder) / "EFI/Linux"
    systems.mkdir(parents=True)
    for name in names:
        (systems / name).touch()
    return Path(folder)


def look_at_the_choice(settings: Path, names: list[str], asked: list[str]) -> None:
    """The chosen system is on the disk, and has passed its trial if nobody asked for it."""
    chosen = chosen_in(settings)
    assert chosen in names
    assert asked or not TRIED.search(chosen)


def check(data: bytes) -> None:
    """The first byte says whether the first name is asked for; the rest are names."""
    names = names_in(data[1:])
    asked = ["--slot", names[0]] if data[:1] > b"\x7f" and names else []
    with tempfile.TemporaryDirectory() as folder:
        disk = disk_with(folder, names)
        before = set(disk.rglob("*"))
        ended = ending_of(disk, asked)
        settings = disk / "loader/loader.conf"
        written = {settings, settings.parent} if ended == 0 else set()
        assert ended in (0, 1), ended
        assert set(disk.rglob("*")) - before == written
        if written:
            look_at_the_choice(settings, names, asked)


def main() -> None:
    """Start Atheris, which only the builder of ClusterFuzzLite has."""
    import atheris

    atheris.Setup(sys.argv, check)
    atheris.Fuzz()


if __name__ == "__main__":
    main()
