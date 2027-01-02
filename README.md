<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

<p align="center">
  <img src="https://cloudcdn.pro/beonux-icons/v1/logos/beonux-icons.svg" alt="Beonux b logo" width="128" />
</p>

<h1 align="center">beonux-recovery</h1>

<p align="center">
  Repair a computer with Beonux from a USB stick. Starting without one comes later.
</p>

<p align="center">
  <a href="https://github.com/beonux/beonux-recovery/actions"><img src="https://img.shields.io/github/actions/workflow/status/beonux/beonux-recovery/ci.yml?event=pull_request&amp;style=for-the-badge&amp;logo=github" alt="Build" height="28" /></a>
  <a href="https://github.com/beonux/beonux-recovery/tree/main"><img src="https://img.shields.io/badge/source-v0.0.1-fc8d62?style=for-the-badge&amp;logo=github" alt="Source v0.0.1" height="28" /></a>
  <a href="DEVELOPMENT.md"><img src="https://img.shields.io/badge/docs-guide-4349C8?style=for-the-badge&amp;labelColor=555555&amp;logo=readthedocs" alt="Docs" height="28" /></a>
  <a href="https://scorecard.dev/viewer/?uri=github.com/beonux/beonux-recovery"><img src="https://img.shields.io/ossf-scorecard/github.com/beonux/beonux-recovery?style=for-the-badge&amp;label=OpenSSF%20Scorecard&amp;logo=openssf" alt="OpenSSF Scorecard" height="28" /></a>
  <a href="https://www.bestpractices.dev/projects/19072"><img src="https://img.shields.io/cii/percentage/19072?style=for-the-badge&amp;label=OpenSSF%20Best%20Practices&amp;logo=openssf" alt="OpenSSF Best Practices" height="28" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-GPL--3.0--or--later-blue.svg?style=for-the-badge" alt="License: GPL-3.0-or-later" height="28" /></a>
  <a href="#requirements"><img src="https://img.shields.io/badge/Bash-93450a.svg?style=for-the-badge&amp;logo=linux" alt="Bash" height="28" /></a>
</p>

<p align="center">
  <img src="https://cloudcdn.pro/beonux-shell/v1/images/demo-1200-0.0.1.webp" alt="The Beonux desktop: the launcher and the control centre open, then the colours change from dark to light." width="100%" />
</p>

---

## Contents

**Getting started**

- [Install](#install)
- [Requirements](#requirements)
- [Quick Start](#quick-start)

**The beonux-recovery ecosystem**

- [The beonux-recovery ecosystem](#the-beonux-recovery-ecosystem)

**Recovery reference**

- [Capabilities at a glance](#capabilities-at-a-glance)
- [Ecosystem comparison](#ecosystem-comparison)
- [Benchmarks](#benchmarks)
- [Features](#features)
- [Configuration](#configuration)
- [Examples](#examples)

**Operational**

- [When not to use beonux-recovery](#when-not-to-use-beonux-recovery)
- [Development](#development)
- [Security](#security)
- [Documentation](#documentation)
- [Stability guarantees](#stability-guarantees)
- [License](#license)

---

## Install

The image of Beonux contains `beonux-recovery`. [Releases](https://github.com/beonux/beonux-recovery/releases) holds the files of each version, once there is one. To install it yourself on a system with mkinitcpio and systemd-boot:

```sh
git clone https://github.com/beonux/beonux-recovery.git
cd beonux-recovery
sudo make install
```

`sudo make uninstall` takes everything away again. To install under `/usr/local`, add `PREFIX=/usr/local` to both `make` commands. [Packaging](docs/PACKAGING.md) has a recipe for Arch Linux.

---

## Requirements

Bash 5, systemd, btrfs-progs, cryptsetup and util-linux, and mkinitcpio to build the recovery system. The tests need only Bash, Make, Git and Python 3. [Each has its reason](docs/DEPENDENCIES.md).

---

## Quick Start

```sh
sudo beonux-recovery status              # what is on the disk
sudo beonux-recovery --dry-run rollback  # what going back would do
sudo beonux-recovery rollback            # go back to the version before
```

[The user manual](docs/USER-MANUAL.md) says what to do when the computer does not start at all.

---

## The beonux-recovery ecosystem

Start with the [Beonux website](https://beonux.com/) for a tour of the desktop, or read the [USB guide](https://github.com/beonux/beonux-core/blob/main/docs/LIVE-ISO.md) to try it on your computer.

| Component | Purpose | Use case |
| :--- | :--- | :--- |
| [beonux.github.io](https://github.com/beonux/beonux.github.io) | The website, beonux.com. | Discover |
| [beonux-wiki](https://github.com/beonux/beonux-wiki) | The handbook, from the first start to troubleshooting. | Discover |
| [beonux-typography](https://github.com/beonux/beonux-typography) | How Beonux uses type, as a website in English and French. | Discover |
| [beonux-core](https://github.com/beonux/beonux-core) | The system image, its installer and its image tests. | Install |
| [beonux-mac](https://github.com/beonux/beonux-mac) | A Mac app that puts Beonux beside macOS. In preparation. | Install |
| [beonux-iso](https://github.com/beonux/beonux-iso) | The earlier builder of a live USB key. Archived: beonux-core does this now. | Install |
| [beonux-calamares](https://github.com/beonux/beonux-calamares) | The earlier graphical installer. Archived: beonux-core does this now. | Install |
| [beonux-shell](https://github.com/beonux/beonux-shell) | The top bar, dock, launcher, control centre and lock screen. | Desktop |
| [beonux-makiniri](https://github.com/beonux/beonux-makiniri) | The window manager of Beonux, and a Mac app with the same layout. | Desktop |
| [beonux-settings](https://github.com/beonux/beonux-settings) | System Settings, one app for every setting. | Desktop |
| [beonux-ai](https://github.com/beonux/beonux-ai) | The offline assistant, off until you turn it on. | Desktop |
| [beonux-fonts](https://github.com/beonux/beonux-fonts) | Beonux Sans, its terminal cut, and fonts for other languages. | Desktop |
| [beonux-icons](https://github.com/beonux/beonux-icons) | The icons, for light and dark. | Desktop |
| [beonux-wallpapers](https://github.com/beonux/beonux-wallpapers) | The wallpapers, each for light and dark. | Desktop |
| [beonux-plymouth](https://github.com/beonux/beonux-plymouth) | The picture while the computer starts. | Desktop |
| [beonux-common](https://github.com/beonux/beonux-common) | The code that the Beonux apps share. In preparation. | Apps |
| [beonux-preview](https://github.com/beonux/beonux-preview) | Pictures and PDF files. In preparation. | Apps |
| [beonux-video](https://github.com/beonux/beonux-video) | Video Player. In preparation. | Apps |
| [beonux-music](https://github.com/beonux/beonux-music) | Audio Player. In preparation. | Apps |
| [beonux-terminal](https://github.com/beonux/beonux-terminal) | Terminal, for people who type commands. In preparation. | Apps |
| [beonux-calculator](https://github.com/beonux/beonux-calculator) | Calculator, with exact fractions, units and a list of sums. In preparation. | Apps |
| [beonux-app-store](https://github.com/beonux/beonux-app-store) | Apps: find and get what does a task. In preparation. | Apps |
| [beonux-calendar](https://github.com/beonux/beonux-calendar) | Calendar, kept in one file on the computer. In preparation. | Apps |
| [beonux-clock](https://github.com/beonux/beonux-clock) | Clock: world times, alarms, a stopwatch and timers. In preparation. | Apps |
| [beonux-qr](https://github.com/beonux/beonux-qr) | QR codes, as a Rust library. | System |
| [beonux-passkey](https://github.com/beonux/beonux-passkey) | Passkeys kept on the computer. In preparation. | System |
| [beonux-decisions](https://github.com/beonux/beonux-decisions) | The rules for updates and for going back, with their proofs. | System |
| [beonux-upgrade](https://github.com/beonux/beonux-upgrade) | Updates: look for one, try it, keep it or go back. | Maintenance |
| [beonux-recovery](https://github.com/beonux/beonux-recovery) | Tools that repair a computer that does not start. | Maintenance |
| [beonux-press](https://github.com/beonux/beonux-press) | Pictures, artwork and facts for reviewers. | Project |
| [beonux-inventory](https://github.com/beonux/beonux-inventory) | Search everything that Beonux is made of. | System |
| [beonux-i18n](https://github.com/beonux/beonux-i18n) | The words of every translation, their style rules and one check. | Project |
| [.github](https://github.com/beonux/.github) | The page of the organisation and the rules of the community. | Project |

---

## Capabilities at a glance

| Area | Capability | Status |
| :--- | :--- | :--- |
| Versions | Shows which version is kept, on trial, or failed | Verified in unit tests |
| Recovery UKI build | Packages `btrfs`, `cryptsetup`, `erofs`, `dm_verity`, `hid_apple`, and `apple_bce` with zstd level 19 | Verified via dry-run & syntax checks |
| Integrity check | Writes and verifies `beonux-recovery.sha256` alongside `/efi/EFI/Linux/beonux-recovery.efi` | Verified in unit tests |
| Repair shell | Unlocks the disk, opens the installed Beonux and gives it the devices of the running system | Tested on an encrypted disk in a virtual machine, not yet on a real computer |
| Pacman automation | Refreshes the recovery UKI automatically via `90-beonux-recovery.hook` on kernel updates | In the package |

---

## Ecosystem comparison

| Tool | Boot medium | Primary recovery target | Leaves your files alone |
| :--- | :---: | :---: | :---: |
| `beonux-recovery` | On-disk EFI System Partition | A/B EROFS UKI slots + the Btrfs volume with your files | Yes |
| `cachyos-recovery` | On-disk EFI System Partition | Mutable Btrfs root + Snapper snapshots | Yes |
| Beonux on a USB stick | External USB flash drive | Bare-metal reinstall or wiped EFI partition | Yes, unless you install again |

See [the comparison](docs/COMPARISON.md) for trade-offs and design notes.

---

## Benchmarks

| Scenario | Result | Environment |
| :--- | ---: | :--- |
| Show ten systems on the disk | 4 ms | Ryzen AI 9 HX 370, 31 December 2026 |
| The checksum of a recovery system of 70 MB | 54 ms | The same |

Not measured yet: the size of the recovery system, and how long it takes to start. See [how to measure](docs/BENCHMARKS.md).

---

## Features

### Boot recovery without a USB stick (not in the image yet)

The image of Beonux 0.0.1 does not contain this file yet. Start from the USB stick instead, and run `beonux-recovery` there.

`build-recovery-uki.sh` writes one file that starts by itself, `/efi/EFI/Linux/beonux-recovery.efi`, and its entry `/efi/loader/entries/beonux-recovery.conf`. Even when no version of Beonux starts, you can choose **Beonux Recovery** in the menu at the start.

### Safe A/B rollback

`sudo beonux-recovery slots` reads `systemd-boot` boot-counting suffixes (`+3-0`, `+0-3`) so you can see immediately which version is kept, on trial, or failed. `beonux-recovery rollback` pins the previous known-good UKI in `loader.conf` without touching your files.

### Hardware-ready initramfs including Apple T2

`mkinitcpio/beonux-recovery.conf` explicitly includes `nvme`, `vmd`, `ahci`, `usb_storage`, `usbhid`, `hid_apple`, and `apple_bce` alongside `btrfs`, `erofs`, `dm_verity`, and `dm_crypt` so internal keyboards and storage work on both AMD Zen 4 desktops and 2019 Intel MacBook Air hardware.

---

## Configuration

Inspect [mkinitcpio/beonux-recovery.conf](mkinitcpio/beonux-recovery.conf) to adjust included kernel modules or compression flags, [efi/beonux-recovery.conf](efi/beonux-recovery.conf) for default kernel command-line parameters, and [pacman/90-beonux-recovery.hook](pacman/90-beonux-recovery.hook) for post-upgrade regeneration.

Environment overrides supported by `bin/beonux-recovery` and `scripts/build-recovery-uki.sh`:

- `BEONUX_EFI_DIR` (default `/efi`)
- `BEONUX_TARGET_ROOT` (default `/run/beonux-target`)
- `BEONUX_KERNEL_IMG` (default `/boot/vmlinuz-linux-cachyos`)
- `BEONUX_DRY_RUN=1` (print mutating actions without executing them)

---

## Examples

Refresh the recovery UKI and verify its checksum on a live Beonux installation:

```sh
sudo /usr/libexec/beonux-recovery/build-recovery-uki.sh
sudo beonux-recovery --efi /efi verify
```

Preview an A/B rollback or Btrfs chroot sequence without modifying disks:

```sh
sudo beonux-recovery --efi /efi --dry-run rollback
sudo beonux-recovery --dry-run chroot
```

---

## When not to use beonux-recovery

Do not rely on `beonux-recovery` if the EFI System Partition itself has been formatted or physically damaged. In that scenario, start Beonux from a USB stick instead, as the [USB guide](https://github.com/beonux/beonux-core/blob/main/docs/LIVE-ISO.md) shows.

---

## Development

```sh
make test
make coverage
```

[The guide](DEVELOPMENT.md) lists every command and what it needs. `.devcontainer/` has the tools.

---

## Security

The program uses no network, chooses only a system that has passed its trial, and writes the recovery system whole or not at all. A fuzzer gives it strange names. [The threat model](docs/THREAT_MODEL.md) says what is covered and what is not.

Report a weakness [privately](SECURITY.md); you get an answer within 14 days.

---

## Documentation

- [User manual](docs/USER-MANUAL.md). Its page in the Beonux handbook is prepared and has no address yet.
- [Architecture](docs/ARCHITECTURE.md), and [decisions](docs/adr)
- [Packaging, for distributions](docs/PACKAGING.md)
- [Dependencies, each with its reason](docs/DEPENDENCIES.md)
- [The guide for developers](DEVELOPMENT.md), and [the plan](docs/IMPLEMENTATION-PLAN.md)
- [How to contribute](CONTRIBUTING.md), and [where to ask](SUPPORT.md)
- [Beonux organisation](https://github.com/beonux)

---

## Stability guarantees

None before the first release: everything can change. From then on the changelog names whatever stops working as before: a command, an option, a file that is written, or the lines that `slots` prints. The program needs Bash 5; a newer one only when a release says so.

---

## License

Beonux Recovery is under [GPL 3.0 or later](LICENSE). The tools around it, such as tests and scripts, are under [MIT](LICENSES/MIT.txt) or [Apache 2.0](LICENSES/Apache-2.0.txt), as you prefer. The [Beonux Icons licence](https://github.com/beonux/beonux-icons/blob/main/LICENSE) sets separate terms for artwork.
