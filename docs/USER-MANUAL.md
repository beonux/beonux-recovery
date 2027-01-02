<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Beonux Recovery: user manual

For a Beonux that does not start, or not well. Your files stay as they are in every step but the last one, where you are root yourself.

## Where to run it

- **Beonux still starts:** open Terminal.
- **It does not:** start Beonux from a USB stick, as the [guide](https://github.com/beonux/beonux-core/blob/main/docs/LIVE-ISO.md) shows, and open Terminal there. The start partition of your disk has to be mounted first: `sudo mount /dev/nvme0n1p1 /mnt`, and then add `--efi /mnt` to each command. `lsblk` shows the names of your disks.

## If you come from another system

| You know | Here | The difference |
| :--- | :--- | :--- |
| Windows: System Restore | `rollback` | The whole system goes back to the version before. Your files stay as they are |
| macOS: Recovery | Beonux on a USB stick | It starts beside the installed system and can look into it or install it again |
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
| kept | It started well before |
| on trial | A new version on its first starts |
| failed | It did not start well, and is not tried again |

## Look into the installed system

```sh
sudo beonux-recovery chroot
```

It finds the disk with your files by itself. If there is more than one, it names them, and you choose with `--device`.

It asks for your passphrase or your recovery key if the disk has a lock. Type the key in small letters and with its dashes. Your files are then in `/run/beonux-target`.

The shell is that of the installed system, with the programs of the running one. Type `exit` to leave, and everything is closed again.

## Check the disk

`sudo beonux-recovery check-fs` looks for faults and repairs nothing. It asks for your passphrase too, and locks the disk again. Do it from the USB stick, because the disk must not be in use.

## Repair the start menu

Start from the USB stick, because the running system cannot replace its own start program. Your versions stay as they are.

1. `lsblk -o PATH,SIZE,PARTTYPENAME` shows the partitions. Take the one of your disk that is an `EFI System`, and not that of the stick.
2. `sudo mount PARTITION /mnt`, with its path in the place of `PARTITION`.
3. `sudo beonux-recovery --efi /mnt repair-boot` copies the start program from the stick to your disk. It also puts the disk at the front of the start list of the computer.

Without step 2 the program says so and writes nothing.

## Step by step

`sudo beonux-recovery menu` asks what to do. A choice that does not work says why, and the menu stays.

## When something goes wrong

| What you see | What helps |
| :--- | :--- |
| "only an administrator can see this" | Put `sudo` before the command |
| "The computer did not take the disk into its start list" | Switch on and choose the disk in the start menu of the computer. Its key is often F12, F10 or Esc, and Option on a Mac |
| "No start partition is mounted" | Mount it and name it with `--efi`, as in [Repair the start menu](#repair-the-start-menu) |
| "A disk is already unlocked" | Leave the repair shell in the other window, or restart the computer |
| "No version of Beonux was found" | The start partition is not where the program looks. Mount it and name it with `--efi` |
| "No version on this disk has passed its trial" | No version has passed its trial yet. Name one with `--slot`, or install again from the USB stick |
| "This disk has one version only" | There is nothing to go back to |
| "The start menu could not be written" | The start partition is full or may only be read. The old start menu is still there |
| "The disk is still locked" | The passphrase was not right. Try again, or use your recovery key, in small letters and with its dashes |
| "The disk could not be opened" | Look for faults with `check-fs` |
| "The computer still starts the version it started before" | The firmware did not take the choice. Choose the version in the start menu |
| "The disk is still unlocked" | Something still uses it. Restart the computer to lock it |

With a damaged start partition, this program cannot help: install again from the USB stick.
