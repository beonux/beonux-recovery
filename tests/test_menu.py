# SPDX-License-Identifier: MIT
"""What a person can choose, and what the program says when a choice cannot be done."""
import fcntl
import os
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

from stand_ins import CLI, NO_FIRMWARE, folder_of, run

ROOT = Path(__file__).resolve().parents[1]


class TestChoices(unittest.TestCase):
    """A start partition in a folder, and stand-ins for the programs of the system."""

    def setUp(self) -> None:
        """An empty start partition."""
        made = tempfile.TemporaryDirectory()
        self.addCleanup(made.cleanup)
        self.root = Path(made.name)
        self.efi = self.root / "efi"
        self.efi.mkdir()

    def systems(self, *names: str) -> None:
        """Put systems on the start partition."""
        for name in names:
            path = self.efi / "EFI/Linux" / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(name, encoding="utf-8")

    def stick(self, *more: str) -> Path:
        """The start partition of a running USB stick, with its start program and these files."""
        stick = self.root / "stick"
        for name in ("EFI/BOOT/BOOTX64.EFI", "EFI/systemd/systemd-bootx64.efi", *more):
            (stick / name).parent.mkdir(parents=True, exist_ok=True)
            (stick / name).write_text(f"trusted {name}", encoding="utf-8")
        return stick

    def said(self, *words: str, code: int = 0, **more: str) -> str:
        """Everything the program says. It must end with this code."""
        if "repair-boot" in words or "menu" in words:
            tool = self.root / "mount-query"
            if not tool.exists():
                folder_of(tool, findmnt='[ "$#" = 4 ] && [ "$1 $2 $3" = "-no FSTYPE --mountpoint" ] && '
                                        '[ "$4" = "$TEST_EFI" ] && [ -n "$TEST_FS" ] && echo "$TEST_FS"')
            more = {"TEST_FS": "vfat", **more, "TEST_EFI": str(self.efi),
                    "PATH": f"{tool}:{more.get('PATH', os.environ['PATH'])}"}
        done = run("--efi", str(self.efi), *words, **more)
        self.assertEqual(done.returncode, code, done.stdout + done.stderr)
        return done.stdout + done.stderr

    def test_a_choice_that_fails_leaves_the_menu_open(self) -> None:
        """Nothing to go back to, nothing to verify, and a shell that ends with an error."""
        said = self.said("menu", typed="2\n5\n6\nexit 3\n9\n1\n3\nq\n", BEONUX_SNAPSHOTS=str(self.root / "none"))
        for words in ("No version on this disk has passed its trial", "There is no recovery system on this disk", "Type a number from 1 to 6, or q.", "Recovery system: not on this disk",
                      "There are no snapshots", "No version of Beonux was found"):
            self.assertIn(words, said)
        self.assertEqual(said.count("=== Beonux Recovery"), 7)

    @unittest.skipIf(os.geteuid() == 0, "root may look everywhere")
    def test_who_may_not_look_hears_that(self) -> None:
        """Nobody is told that there is no system, only because the disk may not be read."""
        self.systems("beonux-0.0.1.efi")
        self.efi.chmod(0)
        self.addCleanup(self.efi.chmod, 0o700)
        for command in ("status", "slots", "rollback", "verify"):
            said = self.said(command, code=1)
            self.assertIn(f"only an administrator can see this (sudo beonux-recovery {command})", said)
            self.assertNotIn("No version", said)

    def test_a_key_from_before_the_question_is_no_answer(self) -> None:
        """A 2 that is typed while the start program is refreshed goes back to no other system."""
        self.systems("beonux-0.0.1.efi", "beonux-0.0.2+0-3.efi")
        programs = folder_of(self.root / "bin", findmnt="echo vfat", bootctl=f'touch "$LOG"; sleep 1; echo "{self.stick("EFI/Linux/beonux_0.0.2.efi")}"')
        log = self.root / "log"
        ours, theirs = os.openpty()
        self.addCleanup(os.close, ours)
        words = ["bash", str(ROOT / "bin/beonux-recovery"), "--efi", str(self.efi), "menu"]
        around = {**os.environ, **NO_FIRMWARE, "PATH": programs, "LOG": str(log)}
        with subprocess.Popen(words, env=around, stdin=theirs, stdout=theirs, stderr=theirs) as menu:
            # A failure below must not wait for a menu that nobody ends. It has ended already if all went well.
            self.addCleanup(menu.kill)
            os.close(theirs)
            self.until_asked(ours)
            os.write(ours, b"4\n")
            deadline = time.monotonic() + 10
            while not log.exists():
                if time.monotonic() >= deadline:
                    menu.kill()
                    self.fail("Recovery never reached the simulated boot partition")
                time.sleep(0.01)
            os.write(ours, b"2\n")
            self.assertIn("The start menu is in order.", self.until_asked(ours))
            os.write(ours, b"q\n")
            self.assertEqual(menu.wait(10), 0)
        self.assertFalse((self.efi / "loader/loader.conf").exists())

    def until_asked(self, screen: int) -> str:
        """What comes on the screen until the menu asks."""
        shown = b""
        while b"Type a number, or q" not in shown:
            shown += os.read(screen, 4096)
        return shown.decode()

    def test_the_menu_ends_when_nobody_can_type(self) -> None:
        """A closed terminal is no error."""
        self.assertEqual(self.said("menu").count("6) Open a command line"), 1)

    def test_the_menu_keeps_a_trial_run_a_trial_run(self) -> None:
        """What was asked for at the start counts for every choice."""
        self.systems("beonux-0.0.1.efi", "beonux-0.0.2+0-3.efi", "beonux-recovery.efi")
        stick = self.stick("EFI/Linux/beonux_0.0.2.efi")
        said = self.said("--dry-run", "menu", typed="2\n4\nq\n", BEONUX_RUNNING_START=str(stick))
        self.assertIn("[dry-run] write default beonux-0.0.1.efi", said)
        self.assertIn(f"[dry-run] cp {stick}/EFI/systemd/systemd-bootx64.efi", said)
        self.assertIn("[dry-run] install ", said)
        self.assertFalse((self.efi / "EFI/systemd").exists() or (self.efi / "loader").exists())

    def test_a_refused_way_back_changes_nothing(self) -> None:
        """One system alone has nothing to go back to, and a name that is not there is refused."""
        self.systems("beonux-0.0.1.efi")
        self.assertIn("This disk has one version only", self.said("rollback", code=1))
        self.assertIn("This version is not on the disk", self.said("rollback", "--slot", "beonux-9.efi", code=1))
        self.assertFalse((self.efi / "loader").exists())

    def test_a_named_system_becomes_the_first_one(self) -> None:
        """Also when the start program has no settings yet."""
        self.systems("beonux-0.0.1.efi", "beonux-0.0.2+0-3.efi")
        self.said("rollback", "--slot", "beonux-0.0.2+0-3.efi")
        self.assertIn("\ndefault beonux-0.0.2+0-3.efi\n", (self.efi / "loader/loader.conf").read_text(encoding="utf-8"))

    def test_the_firmware_is_told_which_system_is_the_first_one(self) -> None:
        """An update that was tried leaves a choice in the firmware, and that one counts more than the file."""
        self.systems("beonux-0.0.1.efi", "beonux-0.0.2.efi")
        kept = self.root / "efivars/LoaderEntryDefault-4a67b082-0a4c-41cf-b6c7-440b29bb8c4f"
        kept.parent.mkdir()
        kept.write_text("beonux-0.0.2.efi", encoding="utf-8")
        log = self.root / "log"
        system = {"BEONUX_EFIVARS": str(kept.parent), "LOG": str(log)}
        works = folder_of(self.root / "works", bootctl='echo "$*" >> "$LOG"')
        self.assertIn("Done. The next start uses", self.said("rollback", PATH=works, **system))
        self.assertEqual(log.read_text(encoding="utf-8"), f"--esp-path={self.efi} set-default beonux-0.0.1.efi\n")
        fails = folder_of(self.root / "fails", bootctl="exit 1")
        said = self.said("rollback", code=1, PATH=fails, **system)
        self.assertIn("still starts the version it started before", said)
        self.assertNotIn("Done. The next start uses", said)

    def test_a_start_menu_that_cannot_be_written_stays_as_it_was(self) -> None:
        """A full start partition, or a power cut in the middle, must not leave half a file."""
        self.systems("beonux_0.0.1.efi", "beonux_0.0.2.efi")
        menu = self.efi / "loader/loader.conf"
        menu.parent.mkdir(parents=True)
        menu.write_text("timeout 3\ndefault beonux_0.0.2.efi\n", encoding="utf-8")
        for name in ("sync", "mv", "grep"):
            with self.subTest(fails=name):
                fails = folder_of(self.root / name, **{name: 'echo "raw words" >&2; exit 2'})
                said = self.said("rollback", code=1, PATH=fails)
                self.assertIn("The start menu could not be written, and stays as it was.", said)
                self.assertNotIn("raw words", said)
                self.assertEqual(menu.read_text(encoding="utf-8"), "timeout 3\ndefault beonux_0.0.2.efi\n")
                self.assertEqual([path.name for path in menu.parent.iterdir()], ["loader.conf"])
        self.said("rollback")
        self.assertEqual(menu.read_text(encoding="utf-8"), "timeout 3\ndefault beonux_0.0.1.efi\n")

    def test_two_at_once_write_one_after_the_other(self) -> None:
        """They use the same name for the new file, and one would take it from the other."""
        self.systems("beonux_0.0.1.efi", "beonux_0.0.2.efi")
        menu = self.efi / "loader/loader.conf"
        first = os.open(self.efi, os.O_RDONLY)
        self.addCleanup(os.close, first)
        fcntl.flock(first, fcntl.LOCK_EX)
        words = ["bash", str(CLI), "--efi", str(self.efi), "rollback"]
        with subprocess.Popen(words, env=os.environ | NO_FIRMWARE, stdout=subprocess.PIPE, text=True) as second:
            with self.assertRaises(subprocess.TimeoutExpired):
                second.wait(0.5)
            self.assertFalse(menu.exists())
            fcntl.flock(first, fcntl.LOCK_UN)
            said, _ = second.communicate(timeout=20)
        self.assertIn("Done. The next start uses beonux_0.0.1.efi.", said)
        self.assertIn("default beonux_0.0.1.efi\n", menu.read_text(encoding="utf-8"))

    def test_the_start_program_is_refreshed_with_its_own_tool(self) -> None:
        """The start menu gets its entry afterwards, and the status shows it."""
        self.systems("beonux-recovery.efi")
        stick = self.stick("EFI/Linux/beonux_0.0.2.efi")
        old = self.efi / "EFI/systemd/systemd-bootx64.efi"
        old.parent.mkdir(parents=True)
        old.write_text("damaged", encoding="utf-8")
        programs = folder_of(self.root / "bin", bootctl=f'echo "$*" >> "$LOG"; echo "{stick}"')
        said = self.said("repair-boot", PATH=programs, LOG=str(self.root / "log"))
        self.assertIn("The start program is written again.", said)
        self.assertIn("The start menu is in order.", said)
        self.assertEqual((self.root / "log").read_text(encoding="utf-8"), "--print-esp-path\n")
        for name in ("EFI/BOOT/BOOTX64.EFI", "EFI/systemd/systemd-bootx64.efi"):
            self.assertEqual((self.efi / name).read_text(encoding="utf-8"), f"trusted {name}")
        self.assertEqual(sorted(path.name for path in self.efi.rglob("*.tmp")), [])
        self.assertFalse((self.efi / "EFI/Linux/beonux_0.0.2.efi").exists(), "the versions stay as they are")
        self.assertIn("Its line in the start menu: there", self.said("status"))

    def test_only_a_running_beonux_lends_its_start_program(self) -> None:
        """Another system has one that this computer may not trust, and a running system does not replace its own."""
        said = self.said("repair-boot", code=1, BEONUX_RUNNING_START=str(self.stick()))
        self.assertIn("Only a running Beonux can write the start program again", said)
        self.assertNotIn("in order", said)
        said = self.said("repair-boot", code=1, BEONUX_RUNNING_START=str(self.efi))
        self.assertIn("The start program of the running system stays as it is.", said)
        self.assertIn("mount -t vfat", said)
        self.assertIn("--efi", said)
        self.assertFalse((self.efi / "EFI").exists())

    def test_repair_requires_a_mounted_fat_target(self) -> None:
        """A directory and another filesystem cannot receive the boot files."""
        stick = self.stick("EFI/Linux/beonux_0.0.2.efi")
        for fs in ("", "autofs", "btrfs", "vfat\next4"):
            with self.subTest(fs=fs):
                said = self.said("repair-boot", code=1, TEST_FS=fs, BEONUX_RUNNING_START=str(stick))
                self.assertIn("--efi", said)
                self.assertIn("mount -t vfat", said)
                self.assertEqual(list(self.efi.iterdir()), [])

    def test_a_fat_partition_on_an_automount_can_be_repaired(self) -> None:
        """findmnt lists the automount and the filesystem opened by looking inside it."""
        stick = self.stick("EFI/Linux/beonux_0.0.2.efi")
        for filesystems in ("autofs\nvfat", "vfat\nautofs"):
            with self.subTest(filesystems=filesystems):
                said = self.said("repair-boot", TEST_FS=filesystems, BEONUX_RUNNING_START=str(stick))
                self.assertIn("The start program is written again.", said)

    def test_dry_run_describes_only_the_planned_boot_repair(self) -> None:
        """Print the commands without announcing a completed repair."""
        stick = self.stick("EFI/Linux/beonux_0.0.2.efi")
        said = self.said("repair-boot", "--dry-run", BEONUX_RUNNING_START=str(stick))
        self.assertIn("[dry-run] cp", said)
        self.assertNotIn("is written again", said)
        self.assertNotIn("is in order", said)
        self.assertEqual(list(self.efi.iterdir()), [])

    def test_empty_bootloader_directories_stop_the_repair(self) -> None:
        """A system image alone cannot replace the missing start program."""
        stick = self.stick("EFI/Linux/beonux_0.0.2.efi")
        for path in (stick / "EFI/BOOT/BOOTX64.EFI", stick / "EFI/systemd/systemd-bootx64.efi"):
            with self.subTest(missing=path.name):
                original = path.read_bytes()
                path.unlink()
                said = self.said("repair-boot", code=1, BEONUX_RUNNING_START=str(stick))
                self.assertIn(".efi", said)
                self.assertEqual(list(self.efi.iterdir()), [])
                path.write_bytes(original)

    def test_a_repaired_disk_gets_only_the_start_menus(self) -> None:
        """Keep unrelated files on the stick and restore each supported firmware menu by name."""
        other = ("EFI/BOOT/notes.efi", "EFI/systemd/drivers/sample.efi")
        stick = self.stick("EFI/Linux/beonux_0.0.2.efi", *other)
        for arch in ("IA32", "AA64"):
            for name in (f"EFI/BOOT/BOOT{arch}.EFI", f"EFI/systemd/systemd-boot{arch.lower()}.efi"):
                (stick / name).write_text(name)
        self.said("repair-boot", BEONUX_RUNNING_START=str(stick))
        for arch in ("X64", "IA32", "AA64"):
            for name in (f"EFI/BOOT/BOOT{arch}.EFI", f"EFI/systemd/systemd-boot{arch.lower()}.efi"):
                self.assertEqual((self.efi / name).read_bytes(), (stick / name).read_bytes())
        for name in other:
            self.assertFalse((self.efi / name).exists(), name)

    def test_a_start_program_that_cannot_be_written_is_told(self) -> None:
        """It said that all was in order."""
        stick = self.stick("EFI/Linux/beonux_0.0.2.efi")
        full = folder_of(self.root / "bin", cp="exit 1")
        said = self.said("repair-boot", code=1, PATH=full, BEONUX_RUNNING_START=str(stick))
        self.assertIn("The start program could not be written.", said)
        self.assertNotIn("in order", said)

    def test_a_disk_is_checked_without_a_change(self) -> None:
        """Only the reading check of Btrfs runs, and without Btrfs the program says so."""
        with_tool = folder_of(self.root / "with", btrfs='echo "btrfs $*"')
        self.assertIn("btrfs check --readonly /dev/disk3", self.said("check-fs", "--device", "/dev/disk3", PATH=with_tool))
        without = folder_of(self.root / "without", alone=True)
        self.assertIn("The program btrfs is missing", self.said("check-fs", "--device", "/dev/disk3", code=1, PATH=without))

    def test_words_that_it_does_not_know_are_refused(self) -> None:
        """A second command and an unknown one."""
        self.assertIn("Unexpected argument: slots", self.said("status", "slots", code=1))
        self.assertIn("Unknown command: erase", self.said("erase", code=1))

    def test_a_recovery_system_is_built_checked_and_entered(self) -> None:
        """With a stand-in for mkinitcpio, and for the name of the person."""
        script = ROOT / "scripts/build-recovery-uki.sh"
        programs = folder_of(self.root / "bin", id='echo "$PERSON"', mkinitcpio='while [ "$1" != --uki ]; do shift; done; echo new > "$2"',
                             **{"beonux-recovery": f'exec bash "{ROOT}/bin/beonux-recovery" "$@"'})
        nobody = run(script=script, PATH=programs, BEONUX_EFI_DIR=str(self.efi), PERSON="1000", BEONUX_KERNEL_IMG="k")
        self.assertEqual((nobody.returncode, list(self.efi.iterdir())), (1, []), nobody.stderr)
        built = run(script=script, PATH=programs, BEONUX_EFI_DIR=str(self.efi), PERSON="0", BEONUX_KERNEL_IMG="k")
        self.assertIn("[build-recovery-uki] Built and verified", built.stdout, built.stderr)
        self.assertEqual(sorted(path.name for path in self.efi.rglob("*") if path.is_file()),
                         ["beonux-recovery.conf", "beonux-recovery.efi", "beonux-recovery.sha256"])

    def test_the_kernel_is_one_that_is_installed(self) -> None:
        """None at first, then the newest of two, and the one of Beonux before all others."""
        def _said() -> str:
            return run(script=ROOT / "scripts/build-recovery-uki.sh", BEONUX_SYSTEM_ROOT=str(self.root), BEONUX_DRY_RUN="1").stdout

        self.assertIn("There is no kernel here yet.", _said())
        for place in ("usr/lib/modules/7.9.1/vmlinuz", "usr/lib/modules/7.10.1/vmlinuz", "boot/vmlinuz-linux-cachyos"):
            kernel = self.root / place
            kernel.parent.mkdir(parents=True, exist_ok=True)
            kernel.touch()
            self.assertIn(f"--kernel {kernel} ", _said())

    def test_the_recovery_system_holds_what_the_program_calls(self) -> None:
        """The hook of mkinitcpio, read with stand-ins for its two functions."""
        hook = ROOT / "mkinitcpio/install/beonux-recovery"
        words = f'add_binary() {{ echo "$1"; }}; add_runscript() {{ echo hook; }}; source "{hook}"; build; help'
        said = subprocess.run(["bash", "-c", words], capture_output=True, text=True, check=True).stdout.splitlines()
        self.assertEqual(said[:8], ["/usr/bin/beonux-recovery", "btrfs", "cryptsetup", "lsblk", "blkid", "findmnt", "sha256sum", "hook"])
        self.assertIn("recovery Unified Kernel Image", said[-1])


if __name__ == "__main__":
    unittest.main()
