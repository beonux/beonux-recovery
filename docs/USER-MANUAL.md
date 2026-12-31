<!-- SPDX-License-Identifier: MIT OR Apache-2.0 -->

# Recovery: the manual

For a Beonux that does not start, or not well. Your files stay as they are in every step but the last one, where you are root yourself.

## Where to run it

- **Beonux still starts:** open Terminal.
- **It does not:** start Beonux from a USB key, as the [guide](https://github.com/beonux/beonux-core/blob/main/docs/LIVE-ISO.md) shows, and open Terminal there. The start partition of your disk has to be mounted first: `sudo mount /dev/nvme0n1p1 /mnt`, and then add `--efi /mnt` to each command. `lsblk` shows the names of your disks.

## If you come from another system

| You know | Here | The difference |
| :--- | :--- | :--- |
| Windows: System Restore | `rollback` | The whole system goes back to the version before. Your files stay as they are |
| macOS: Recovery | Beonux on a USB key | It starts beside the installed system and can look into it or install it again |
| Timeshift, Snapper: the system | `slots`, `rollback` | There are two whole versions of the system, and nothing to choose from a long list |
| Snapper: your files | `snapshots` | It lists the snapshots in `/.snapshots`, if there are any, and brings nothing back by itself. A snapshot is on the same disk, so keep a backup too |
| `fsck` | `check-fs` | It only looks, and repairs nothing |
| `arch-chroot`, `cachyos-recovery` | `chroot` | It unlocks and mounts the disk by itself, and closes both when you leave |

The first steps:

1. `sudo beonux-recovery status` shows what is on the disk. It changes nothing.
2. Put `--dry-run` before a command to see what it would do.
3. Run the command without it.

## Go back to the version before

```sh
sudo beonux-recovery slots
sudo beonux-recovery --dry-run rollback
sudo beonux-recovery rollback
```

The first shows what is on the disk, the second what would happen, the third does it. Restart the computer after that.

| State | What it means |
| :--- | :--- |
| blessed | It started well before |
| unblessed (testing) | A new version on its first starts |
| failed (0 tries left) | It did not start well, and is not tried again |

## Look into the installed system

```sh
sudo beonux-recovery chroot --device /dev/nvme0n1p3
```

It asks for your passphrase or your recovery key if the disk is locked. Your files are then in `/mnt/beonux-target`. The shell is that of the installed system, with the programs of the running one. Type `exit` to leave, and everything is closed again.

## Check the disk

`sudo beonux-recovery check-fs --device /dev/nvme0n1p3` looks for faults and repairs nothing. Do it from the USB key, because the disk must not be in use.

## Step by step

`sudo beonux-recovery menu` asks what to do. A choice that does not work says why, and the menu stays.

## When something goes wrong

| What you see | What helps |
| :--- | :--- |
| "No Beonux A/B UKI entries found" | The start partition is not where the program looks. Mount it and name it with `--efi` |
| "No blessed UKI slot exists for rollback" | No version has passed its trial yet. Name one with `--slot`, or install again from the USB key |
| "Only 1 blessed UKI slot exists" | There is nothing to go back to |
| "The computer still starts the version it started before" | The firmware did not take the choice. Choose the version in the start menu |
| "The disk is still unlocked" | Something still uses it. Restart the computer to lock it |

If the start partition itself is damaged, this program cannot help: install again from the USB key.
