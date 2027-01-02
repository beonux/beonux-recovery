# SPDX-License-Identifier: MIT
"""The repair shell, with stand-ins for the programs that touch a disk. They write down what they are asked."""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

CLI = Path(__file__).resolve().parent.parent / "bin" / "beonux-recovery"
# An installed Beonux has one Btrfs volume without parts, so asking for a part fails as it does on a real disk.
MOUNT = '''case "$*" in
  *"$DAMAGED"*) exit 32 ;;
  *subvol=*) echo "mount: fsconfig() failed: No such file or directory" >&2; exit 32 ;;
  *"$DISK "*) mkdir -p "$TARGET/$FOLDER" ;;
esac'''

LOCK = '''case "$1" in
  isLuks) exit "$PLAIN" ;;
  status) [ -e "$OPEN" ] || exit 4 ;;
  open) [ "$REFUSED" = 0 ] && touch "$OPEN"; [ -z "$EARLY" ] || kill -s "$EARLY" "$PPID"; exit "$REFUSED" ;;
  close) [ -e "$OPEN" ] || exit 4; [ "$STUCK" = 0 ] && rm "$OPEN"; exit "$STUCK" ;;
esac'''


# The running stick has files too, and they are in use. The installed disk has its files in the eighth partition.
DISKS = '''case "$*" in
  *PARTTYPE*) printf '%s\\n' "/dev/sda4 $ROOT" "/dev/nvme0n1p1 c12a7328-f81f-11d2-ba4b-00a0c93ec93b" $INSTALLED | tr @ ' ' ;;
  *sda4) printf '\\n/\\n' ;;
  *) echo ;;
esac'''
ROOT = "4f68bce3-e8cd-4db1-96e7-fbcaf984b709"


class TestRepairShell(unittest.TestCase):
    """One disk, plain or locked."""

    def setUp(self) -> None:
        """Put the stand-ins first on the path."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        (self.root / "bin").mkdir()
        for name, extra in (("mount", MOUNT), ("umount", ""), ("chroot", '[ -z "$STOP" ] || kill -s "$STOP" "$PPID"'), ("cryptsetup", LOCK), ("lsblk", DISKS), ("btrfs", "")):
            program = self.root / "bin" / name
            program.write_text(f'#!/bin/sh\necho "{name} $*" >> "$SAID"\n{extra}\n')
            program.chmod(0o755)

    def shell(self, *options: str, command: str = "chroot", disk: str = "/dev/disk3", locked: bool = False, folder: str = "usr", **more: str) -> tuple[int, str, list[str]]:
        """Open the repair shell: how it ended, what it said and what it asked the system to do."""
        said, target = self.root / "said", self.root / "target"
        said.unlink(missing_ok=True)
        names = {"PATH": f"{self.root / 'bin'}:{os.environ['PATH']}", "SAID": str(said), "TARGET": str(target), "FOLDER": folder,
                 "DISK": "/dev/mapper/beonux-recovery-root" if locked else disk, "PLAIN": "0" if locked else "1", "STUCK": "0", "STOP": "", "EARLY": "", "OPEN": str(self.root / "open"), "ROOT": ROOT, "INSTALLED": "", "REFUSED": "0", "DAMAGED": "no disk"} | more
        done = subprocess.run(["bash", str(CLI), "--root", str(target), *options, command, *(["--device", disk] if disk else [])],
                              capture_output=True, text=True, env=os.environ | names, check=False)
        asked = said.read_text().replace(str(target), "TARGET").splitlines() if said.exists() else []
        return done.returncode, done.stdout + done.stderr, [line for line in asked if "isLuks" not in line and "cryptsetup status" not in line]

    def test_the_repair_shell_opens_on_the_one_volume_of_beonux(self) -> None:
        """It once asked for four volumes that no Beonux has, and stopped at the first."""
        code, said, asked = self.shell()
        self.assertEqual(code, 0, said)
        self.assertEqual(asked[:2], ["mount -o noatime /dev/disk3 TARGET", "mount -o bind,ro /usr TARGET/usr"])
        self.assertTrue(asked[-2].startswith("chroot TARGET /usr/bin/env -i"), asked)
        self.assertEqual(asked[-1], "umount --recursive TARGET")

    def test_a_locked_disk_is_opened_and_locked_again(self) -> None:
        """Otherwise a second try would find it open, and fail."""
        code, said, asked = self.shell(locked=True)
        self.assertEqual(code, 0, said)
        self.assertIn("Type your passphrase or your recovery key.", said)
        self.assertEqual(asked[0], "cryptsetup open /dev/disk3 beonux-recovery-root")
        self.assertEqual(asked[-2:], ["umount --recursive TARGET", "cryptsetup close beonux-recovery-root"])

    def test_a_stopped_repair_shell_locks_the_disk_too(self) -> None:
        """Ctrl-C, a closed terminal or a request to end must not leave the files open."""
        for stop in ("INT", "HUP", "TERM"):
            with self.subTest(stop=stop):
                code, said, asked = self.shell(locked=True, STOP=stop)
                self.assertEqual(code, 130, said)
                self.assertEqual(asked[-2:], ["umount --recursive TARGET", "cryptsetup close beonux-recovery-root"])

    def test_a_stop_at_the_passphrase_locks_the_disk_too(self) -> None:
        """Between the lock and the next step nothing closed it again."""
        for command in ("chroot", "check-fs"):
            for stop in ("INT", "HUP", "TERM"):
                with self.subTest(command=command, stop=stop):
                    code, said, asked = self.shell(command=command, locked=True, EARLY=stop)
                    self.assertEqual(code, 130, said)
                    self.assertEqual(asked[-1], "cryptsetup close beonux-recovery-root")
                    self.assertFalse((self.root / "open").exists())

    def test_a_disk_that_another_window_opened_stays_open(self) -> None:
        """Somebody works on it there. This window touches nothing."""
        (self.root / "open").touch()
        for command in ("chroot", "check-fs"):
            with self.subTest(command=command):
                code, said, asked = self.shell(command=command, locked=True)
                self.assertEqual((code, asked), (1, []), said)
                self.assertIn("A disk is already unlocked. Leave the repair shell in the other window", said)
                self.assertTrue((self.root / "open").exists())

    def test_a_disk_that_stays_open_is_told(self) -> None:
        """Another program may still use it. The person has to know."""
        self.assertIn("The disk is still unlocked. Restart the computer", self.shell(locked=True, STUCK="5")[1])
        (self.root / "open").unlink()

    def test_a_wrong_passphrase_says_what_to_do(self) -> None:
        """Nothing is mounted then."""
        code, said, asked = self.shell(locked=True, REFUSED="2")
        self.assertEqual((code, asked), (1, ["cryptsetup open /dev/disk3 beonux-recovery-root"]))
        self.assertIn("The disk is still locked. Try again, with your passphrase or your recovery key.", said)
        self.assertNotIn("still unlocked", said)

    def test_a_damaged_disk_says_what_to_do_and_is_locked_again(self) -> None:
        """The check of the disk is the next step."""
        code, said, asked = self.shell(locked=True, DAMAGED="-o noatime")
        self.assertEqual((code, asked[-1]), (1, "cryptsetup close beonux-recovery-root"))
        self.assertIn("The disk could not be opened. Check it with beonux-recovery check-fs --device /dev/disk3.", said)

    def test_a_locked_disk_is_unlocked_for_the_check_and_locked_again(self) -> None:
        """Without this Btrfs finds nothing to check on an installed Beonux."""
        code, said, asked = self.shell(command="check-fs", locked=True)
        self.assertEqual(code, 0, said)
        self.assertEqual(asked, ["cryptsetup open --readonly /dev/disk3 beonux-recovery-root",
                                 "btrfs check --readonly /dev/mapper/beonux-recovery-root", "cryptsetup close beonux-recovery-root"])

    def test_the_disk_with_the_files_is_found_by_its_type(self) -> None:
        """The disk of the running system is never the one. With two others the person chooses."""
        two = ["/dev/nvme0n1p8", "/dev/sdb4"]
        for command in ("chroot", "check-fs"):
            with self.subTest(command=command):
                code, said, asked = self.shell(command=command, disk="", INSTALLED=f"{two[0]}@{ROOT}")
                self.assertEqual(code, 0, said)
                self.assertTrue(any(two[0] in line for line in asked), asked)
                code, said, _ = self.shell(command=command, disk="", INSTALLED=" ".join(f"{one}@{ROOT}" for one in two))
                self.assertEqual(code, 1)
                self.assertIn("More than one disk may be the one: /dev/nvme0n1p8 /dev/sdb4. Name it with --device.", said)
                code, said, _ = self.shell(command=command, disk="")
                self.assertEqual(code, 1)
                self.assertIn("No disk with Beonux was found that is not in use.", said)

    def test_a_disk_without_beonux_is_refused_and_closed(self) -> None:
        """A backup disk may be a Btrfs volume too."""
        code, said, asked = self.shell(folder="photos")
        self.assertEqual(code, 1)
        self.assertIn("No Beonux on /dev/disk3", said)
        self.assertEqual(asked, ["mount -o noatime /dev/disk3 TARGET", "umount --recursive TARGET"])

    def test_a_dry_run_of_the_repair_shell_touches_nothing(self) -> None:
        """It says each step."""
        code, said, asked = self.shell("--dry-run")
        self.assertEqual((code, asked), (0, []), said)
        self.assertIn("[dry-run] mount -o bind,ro /usr", said)

    def test_the_start_menu_names_no_recovery_system_that_is_missing(self) -> None:
        """An entry without its file would lead a person in trouble to an error."""
        start = self.root / "efi"
        said = subprocess.run(["bash", str(CLI), "--efi", str(start), "install-entry"], capture_output=True, text=True, check=True).stdout
        self.assertIn("No recovery system on this disk", said)
        self.assertFalse((start / "loader/entries").exists())


if __name__ == "__main__":
    unittest.main()
