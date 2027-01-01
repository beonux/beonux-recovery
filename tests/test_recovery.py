# SPDX-License-Identifier: MIT
"""Unit tests for beonux-recovery CLI, A/B slot rollback, and UKI verification."""
import hashlib
import itertools
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from stand_ins import NO_FIRMWARE

ROOT = Path(__file__).resolve().parent.parent
CLI = ROOT / "bin" / "beonux-recovery"
BUILD_SCRIPT = ROOT / "scripts" / "build-recovery-uki.sh"


def run_cli(*args: str, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    """Function `run_cli`."""
    merged = os.environ | NO_FIRMWARE
    if env:
        merged.update(env)
    return subprocess.run(
        ["bash", str(CLI), *args],
        capture_output=True,
        text=True,
        env=merged,
        check=False,
    )


def wanted_by_the_rule(names: list[str]) -> str | None:
    """The system that the model in proofs/ goes back to. One whose trial still runs has a plus sign in its name."""
    blessed = [name for name in names if "+" not in name]
    if len(blessed) > 1:
        return blessed[-2]
    return blessed[0] if blessed and len(names) > 1 else None


class TestBeonuxRecovery(unittest.TestCase):
    """Class `TestBeonuxRecovery`."""
    def test_it_tells_its_version_and_its_commands(self) -> None:
        """Function `test_it_tells_its_version_and_its_commands`."""
        res = run_cli("version")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("beonux-recovery 0.0.1", res.stdout)

        help_res = run_cli("--help")
        self.assertEqual(help_res.returncode, 0, help_res.stderr)
        self.assertIn("rollback", help_res.stdout)
        self.assertIn("snapshots", help_res.stdout)

    def test_the_version_is_an_option_too(self) -> None:
        """As with every program, `--version` works beside the command."""
        for option in ("-V", "--version"):
            self.assertEqual(run_cli(option).stdout, "beonux-recovery 0.0.1\n")

    def test_an_option_without_its_value_says_so(self) -> None:
        """A sentence, and not what Bash says about a missing word."""
        for option in ("--efi", "--root", "--slot", "--dir", "--device"):
            res = run_cli("rollback", option)
            self.assertEqual((res.returncode, res.stderr), (1, f"[beonux-recovery] ERROR: {option} needs a value after it\n"))

    def test_only_the_name_of_a_system_is_a_slot(self) -> None:
        """A path or a second line would end up in the settings of the start menu."""
        with tempfile.TemporaryDirectory() as td:
            efi = Path(td)
            (efi / "EFI/Linux").mkdir(parents=True)
            (efi / "EFI/other.efi").touch()
            for slot in ("../other.efi", "a.efi\ntimeout 0", "", "beonux.conf"):
                res = run_cli("--efi", str(efi), "rollback", "--slot", slot)
                self.assertEqual(res.returncode, 1, res.stdout)
            self.assertFalse((efi / "loader").exists())

    def test_each_system_is_shown_with_its_state(self) -> None:
        """Function `test_each_system_is_shown_with_its_state`."""
        with tempfile.TemporaryDirectory() as td:
            efi = Path(td) / "efi"
            linux_dir = efi / "EFI" / "Linux"
            linux_dir.mkdir(parents=True)
            (linux_dir / "beonux-0.0.1.efi").write_bytes(b"slot-a")
            (linux_dir / "beonux-0.0.2+2-0.efi").write_bytes(b"slot-b-testing")
            (linux_dir / "beonux-0.0.3+0-3.efi").write_bytes(b"slot-c-failed")
            (linux_dir / "beonux-recovery.efi").write_bytes(b"recovery")

            res = run_cli("--efi", str(efi), "status")
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("Recovery system: there", res.stdout)
            self.assertIn("beonux-0.0.1.efi", res.stdout)
            self.assertIn("kept", res.stdout)
            self.assertIn("on trial", res.stdout)
            self.assertIn("failed", res.stdout)
            self.assertNotIn("beonux-recovery.efi  ", res.stdout)

    def test_rollback_pins_previous_good_slot(self) -> None:
        """Function `test_rollback_pins_previous_good_slot`."""
        with tempfile.TemporaryDirectory() as td:
            efi = Path(td) / "efi"
            linux_dir = efi / "EFI" / "Linux"
            loader_dir = efi / "loader"
            linux_dir.mkdir(parents=True)
            loader_dir.mkdir(parents=True)
            (linux_dir / "beonux-0.0.1.efi").write_bytes(b"v1")
            (linux_dir / "beonux-0.0.2.efi").write_bytes(b"v2")
            (linux_dir / "beonux-0.0.3+0-3.efi").write_bytes(b"v3-failed")
            (loader_dir / "loader.conf").write_text("timeout 3\ndefault beonux-0.0.2.efi\n", encoding="utf-8")

            dry = run_cli("--efi", str(efi), "--dry-run", "rollback")
            self.assertEqual(dry.returncode, 0, dry.stderr)
            self.assertIn("[dry-run] write default beonux-0.0.1.efi", dry.stdout)
            self.assertIn("default beonux-0.0.2.efi", (loader_dir / "loader.conf").read_text(encoding="utf-8"))

            real = run_cli("--efi", str(efi), "rollback")
            self.assertEqual(real.returncode, 0, real.stderr)
            conf = (loader_dir / "loader.conf").read_text(encoding="utf-8")
            self.assertIn("default beonux-0.0.1.efi", conf)
            self.assertNotIn("default beonux-0.0.2.efi", conf)

    def test_rollback_follows_the_rule_that_is_proved(self) -> None:
        """Every list of up to three systems gives what the model in proofs/ gives."""
        for states in (s for n in range(4) for s in itertools.product(("", "+3", "+2-1", "+0-3"), repeat=n)):
            names = [f"beonux_0.0.{at}{state}.efi" for at, state in enumerate(states, start=9)]
            wanted = wanted_by_the_rule(names)
            with self.subTest(names=names), tempfile.TemporaryDirectory() as tmp:
                linux_dir = Path(tmp, "EFI", "Linux")
                linux_dir.mkdir(parents=True)
                for name in names:
                    (linux_dir / name).write_bytes(b"slot")
                told = run_cli("--efi", tmp, "--dry-run", "rollback")
                self.assertEqual(told.returncode, int(wanted is None), told.stderr)
                self.assertEqual(f"Going back to {wanted}\n" in told.stdout, wanted is not None)

    def test_rollback_recovers_single_blessed_slot_when_candidate_exhausted(self) -> None:
        """With 1 blessed slot and 1 exhausted (+0-3) slot, rollback MUST select the blessed slot."""
        with tempfile.TemporaryDirectory() as td:
            efi = Path(td) / "efi"
            linux_dir = efi / "EFI" / "Linux"
            loader_dir = efi / "loader"
            linux_dir.mkdir(parents=True)
            loader_dir.mkdir(parents=True)
            (linux_dir / "beonux_0.0.1.efi").write_bytes(b"slot-a-blessed")
            (linux_dir / "beonux_0.0.2+0-3.efi").write_bytes(b"slot-b-exhausted")
            (loader_dir / "loader.conf").write_text("timeout 3\ndefault beonux_0.0.2+0-3.efi\n", encoding="utf-8")

            res = run_cli("--efi", str(efi), "rollback")
            self.assertEqual(res.returncode, 0, res.stderr)
            conf = (loader_dir / "loader.conf").read_text(encoding="utf-8")
            self.assertIn("default beonux_0.0.1.efi", conf)
            self.assertNotIn("default beonux_0.0.2+0-3.efi", conf)

            # With zero healthy slots, rollback MUST fail cleanly
            (linux_dir / "beonux_0.0.1.efi").unlink()
            empty_res = run_cli("--efi", str(efi), "rollback")
            self.assertNotEqual(empty_res.returncode, 0)
            self.assertIn("No version on this disk has passed its trial", empty_res.stderr)

    def test_rollback_refuses_unblessed_trial_when_no_blessed_slot_exists(self) -> None:
        """With 1 unblessed trial (+2-0) and 1 exhausted (+0-3) slot, rollback MUST refuse and report no blessed slot."""
        with tempfile.TemporaryDirectory() as td:
            efi = Path(td) / "efi"
            linux_dir = efi / "EFI" / "Linux"
            loader_dir = efi / "loader"
            linux_dir.mkdir(parents=True)
            loader_dir.mkdir(parents=True)
            (linux_dir / "beonux_0.0.2+2-0.efi").write_bytes(b"slot-trial-unblessed")
            (linux_dir / "beonux_0.0.3+0-3.efi").write_bytes(b"slot-exhausted")
            (loader_dir / "loader.conf").write_text("timeout 3\ndefault beonux_0.0.3+0-3.efi\n", encoding="utf-8")

            res = run_cli("--efi", str(efi), "rollback")
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("No version on this disk has passed its trial", res.stderr)

            # Adding a genuinely blessed slot allows rollback to select ONLY the blessed slot
            (linux_dir / "beonux_0.0.1.efi").write_bytes(b"slot-blessed")
            ok = run_cli("--efi", str(efi), "rollback")
            self.assertEqual(ok.returncode, 0, ok.stderr)
            self.assertIn("default beonux_0.0.1.efi", (loader_dir / "loader.conf").read_text(encoding="utf-8"))

    def test_rollback_refuses_fresh_plus_tries_trial_without_done_suffix(self) -> None:
        """A fresh +3.efi trial beside an exhausted +0-3.efi MUST be classified unblessed and refused."""
        with tempfile.TemporaryDirectory() as td:
            efi = Path(td) / "efi"
            linux_dir = efi / "EFI" / "Linux"
            linux_dir.mkdir(parents=True)
            (linux_dir / "beonux_0.0.2+3.efi").write_bytes(b"fresh-trial-no-dash")
            (linux_dir / "beonux_0.0.3+0-3.efi").write_bytes(b"exhausted")

            slots_res = run_cli("--efi", str(efi), "slots")
            self.assertEqual(slots_res.returncode, 0, slots_res.stderr)
            self.assertIn("beonux_0.0.2+3.efi", slots_res.stdout)
            self.assertIn("on trial", slots_res.stdout)

            rb_res = run_cli("--efi", str(efi), "rollback")
            self.assertNotEqual(rb_res.returncode, 0)
            self.assertIn("No version on this disk has passed its trial", rb_res.stderr)

    def test_a_changed_recovery_image_is_refused(self) -> None:
        """Function `test_a_changed_recovery_image_is_refused`."""
        with tempfile.TemporaryDirectory() as td:
            efi = Path(td) / "efi"
            linux_dir = efi / "EFI" / "Linux"
            linux_dir.mkdir(parents=True)
            uki = linux_dir / "beonux-recovery.efi"
            uki.write_bytes(b"fake-recovery-uki-payload")

            install_res = run_cli("--efi", str(efi), "install-entry")
            self.assertEqual(install_res.returncode, 0, install_res.stderr)
            entry = efi / "loader" / "entries" / "beonux-recovery.conf"
            self.assertTrue(entry.is_file())
            self.assertIn("rd.beonux.recovery=1", entry.read_text(encoding="utf-8"))

            digest = hashlib.sha256(b"fake-recovery-uki-payload").hexdigest()
            sums = linux_dir / "beonux-recovery.sha256"
            sums.write_text(f"{digest}  beonux-recovery.efi\n", encoding="utf-8")

            ok = run_cli("--efi", str(efi), "verify")
            self.assertEqual(ok.returncode, 0, ok.stderr)
            self.assertIn("The recovery system is whole", ok.stdout)

            uki.write_bytes(b"tampered-uki")
            bad = run_cli("--efi", str(efi), "verify")
            self.assertNotEqual(bad.returncode, 0)
            self.assertIn("The recovery system is damaged or changed", bad.stderr)

    def test_every_snapshot_is_listed(self) -> None:
        """Function `test_every_snapshot_is_listed`."""
        with tempfile.TemporaryDirectory() as td:
            snaps = Path(td) / ".snapshots"
            (snaps / "1" / "snapshot").mkdir(parents=True)
            (snaps / "2" / "snapshot").mkdir(parents=True)

            res = run_cli("snapshots", "--dir", str(snaps))
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("1", res.stdout)
            self.assertIn("2", res.stdout)

    def test_a_dry_run_builds_nothing_and_shows_the_command(self) -> None:
        """Both commands, and the parts that the system has to have."""
        with tempfile.TemporaryDirectory() as td:
            env = os.environ.copy()
            env["BEONUX_DRY_RUN"] = "1"
            env["BEONUX_EFI_DIR"] = td
            env["BEONUX_KERNEL_IMG"] = "/a/kernel"
            res = subprocess.run(
                ["bash", str(BUILD_SCRIPT)],
                capture_output=True,
                text=True,
                env=env,
                check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("[dry-run] mkinitcpio", res.stdout)
            self.assertIn("beonux-recovery.sha256", res.stdout)

        conf = (ROOT / "mkinitcpio" / "beonux-recovery.conf").read_text(encoding="utf-8")
        for required in ("btrfs", "erofs", "dm_verity", "dm_crypt", "hid_apple", "apple_bce", "beonux-recovery"):
            self.assertIn(required, conf)


if __name__ == "__main__":
    unittest.main()
