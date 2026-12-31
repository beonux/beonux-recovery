#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau and Beonux contributors
# SPDX-License-Identifier: MIT OR Apache-2.0
"""Measure how long beonux-recovery takes, with ten systems on a disk, and fail above the limit.

Each number is the middle one of eleven runs, with the start of Bash in it.
"""

import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

PROGRAM = Path(__file__).resolve().parent.parent / "bin/beonux-recovery"
CALLS = {
    "what is on the disk": ["status"],
    "the way back, only shown": ["--dry-run", "rollback"],
    "the checksum of 70 MB": ["verify"],
}
# A person takes less than this as "at once". A small computer may need ten times what ours needs.
LIMIT = 500.0


def time_of(efi: Path, words: list[str]) -> float:
    """The middle of eleven runs, in milliseconds."""
    times = []
    for _ in range(11):
        start = time.perf_counter()
        subprocess.run(["bash", str(PROGRAM), "--efi", str(efi), *words], stdout=subprocess.DEVNULL, check=True)
        times.append((time.perf_counter() - start) * 1000)
    return statistics.median(times)


def main() -> int:
    """Make a disk with ten systems and a recovery system of 70 MB, and measure each call."""
    with tempfile.TemporaryDirectory() as folder:
        efi = Path(folder)
        systems = efi / "EFI/Linux"
        systems.mkdir(parents=True)
        for number in range(1, 11):
            (systems / f"beonux-0.0.{number}.efi").touch()
        (systems / "beonux-recovery.efi").write_bytes(bytes(70_000_000))
        with (systems / "beonux-recovery.sha256").open("w", encoding="utf-8") as sums:
            subprocess.run(["sha256sum", str(systems / "beonux-recovery.efi")], stdout=sums, check=True)
        measured = {name: time_of(efi, words) for name, words in CALLS.items()}
    for name, each in measured.items():
        print(f"{each:7.1f} ms  {name}")
    return 1 if max(measured.values()) > LIMIT else 0


if __name__ == "__main__":
    sys.exit(main())
