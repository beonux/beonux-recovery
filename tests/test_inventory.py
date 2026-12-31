# SPDX-FileCopyrightText: 2026 Sebastien Rousseau and Beonux contributors
# SPDX-License-Identifier: MIT OR Apache-2.0
"""The page that gives the reason of each dependency."""

import contextlib
import io
import runpy
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def told(script: str) -> tuple[object, str]:
    """How a script ends that is started by itself, and what it prints."""
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
        try:
            runpy.run_path(str(ROOT / "scripts" / script), run_name="__main__")
        except SystemExit as end:
            return end.code, out.getvalue()
    raise AssertionError("a script ends with a status")


class TestInventory(unittest.TestCase):
    """Every direct dependency has its reason."""

    def setUp(self) -> None:
        """The check as a table of its names."""
        self.check = runpy.run_path(str(ROOT / "scripts/check_inventory.py"))

    def test_each_kind_of_dependency_is_found(self) -> None:
        """Crates of others, actions, programs and images; not our own crates, and no option."""
        used = self.check["used_by"]({
            "Cargo.toml": '[dependencies]\ngtk = { package = "gtk4" }\nours = { path = "x" }\n'
                          '[target.x.dev-dependencies]\nlibc = "1"\n',
            ".github/workflows/ci.yml": "- uses: actions/checkout@1\n- run: cargo install --locked one --version =1\n"
                                        "- run: docker run debian:trixie@sha256:0\n",
            ".devcontainer/Dockerfile": "FROM ubuntu:26.04@sha256:0\nRUN cargo install --git https://a.b/c two \\\n  --rev abc\n",
            "other.yml": "uses: nobody/nothing@1",
        })
        self.assertEqual(used, {"gtk4", "libc", "actions/checkout", "one", "debian", "ubuntu", "two"})

    def test_each_difference_with_the_page_is_named(self) -> None:
        """One without a line, one that is gone and one without a reason."""
        page = "| `a` | 1 | It draws the window |\n| `b` | 1 | needed |\n"
        self.assertEqual(self.check["faults_in"](page, {"a", "c"}), [
            "c has no line in docs/DEPENDENCIES.md", "b is in docs/DEPENDENCIES.md, and nothing uses it", "b has no reason",
        ])

    def test_the_page_of_this_repository_is_whole(self) -> None:
        """The check passes when it is started by itself."""
        status, said = told("check_inventory.py")
        self.assertEqual(status, 0, said)
