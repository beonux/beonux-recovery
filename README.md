<!-- SPDX-License-Identifier: MIT -->

<p align="center">
  <img src="https://cloudcdn.pro/beonux-icons/v1/logos/beonux-icons.svg" alt="Beonux b logo" width="128" />
</p>

<h1 align="center">beonux-recovery</h1>

<p align="center">
  Recover Beonux OS directly from the EFI System Partition without a USB stick, rolling back A/B slots or repairing Btrfs and LUKS2 safely.
</p>

<p align="center">
  <a href="https://github.com/beonux/beonux-recovery/actions"><img src="https://img.shields.io/github/actions/workflow/status/beonux/beonux-recovery/ci.yml?event=pull_request&amp;style=for-the-badge&amp;logo=github" alt="Build" height="28" /></a>
  <a href="https://github.com/beonux/beonux-recovery/tree/main"><img src="https://img.shields.io/badge/source-v0.0.1-fc8d62?style=for-the-badge&amp;logo=github" alt="Source v0.0.1" height="28" /></a>
  <a href="DEVELOPMENT.md"><img src="https://img.shields.io/badge/docs-guide-4349C8?style=for-the-badge&amp;labelColor=555555&amp;logo=readthedocs" alt="Docs" height="28" /></a>
  <a href="https://scorecard.dev/viewer/?uri=github.com/beonux/beonux-recovery"><img src="https://img.shields.io/ossf-scorecard/github.com/beonux/beonux-recovery?style=for-the-badge&amp;label=OpenSSF%20Scorecard&amp;logo=openssf" alt="OpenSSF Scorecard" height="28" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg?style=for-the-badge" alt="License: MIT" height="28" /></a>
  <a href="#requirements"><img src="https://img.shields.io/badge/Bash-93450a.svg?style=for-the-badge&amp;logo=linux" alt="Bash" height="28" /></a>
</p>

<p align="center">
  <img src="https://cloudcdn.pro/beonux-shell/v1/images/demo-1200-0.0.1.webp" alt="Beonux Shell on niri. Open the launcher and control centre, then switch from Dusk to Porcelain." width="100%" />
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

`beonux-recovery` builds a self-contained EFI recovery Unified Kernel Image (`beonux-recovery.efi`) and CLI/TUI inspired by [CachyOS Recovery](https://github.com/CachyOS/cachyos-recovery). Clone the repository to inspect, test, or stage an installation.

```sh
git clone --branch feat/v0.0.1 https://github.com/beonux/beonux-recovery.git
cd beonux-recovery
```

---

## Requirements

Building a real recovery UKI on a Linux host requires `bash`, `mkinitcpio`, `btrfs-progs`, `cryptsetup`, and `systemd` (`bootctl`). Running `make test` and staged `DESTDIR` checks requires only `bash`, `make`, and Python 3.

---

## Quick Start

```sh
make test
stage=$(mktemp -d)
make install DESTDIR="$stage"
"$stage/usr/bin/beonux-recovery" --help
```

To inspect an EFI partition without writing any changes:

```sh
beonux-recovery --efi /efi status
beonux-recovery --efi /efi --dry-run rollback
```

---

## The beonux-recovery ecosystem

Start with the [Beonux website](https://beonux.com/) for a desktop tour, or read the [USB guide](https://github.com/beonux/beonux-core/blob/main/docs/LIVE-ISO.md) to try it on your hardware.

| Area | Repository | What you’ll find |
| --- | --- | --- |
| Discover | [beonux.github.io](https://github.com/beonux/beonux.github.io) | Explore the website and see how the desktop works. |
| Discover | [beonux-wiki](https://github.com/beonux/beonux-wiki) | Read the handbook, from the first boot to troubleshooting. |
| Install | [beonux-iso](https://github.com/beonux/beonux-iso) | Look up the earlier builder of a live USB key. The image of beonux-core replaces it. |
| Install | [beonux-core](https://github.com/beonux/beonux-core) | Inspect the CachyOS image, CPU profiles and verified system files. |
| Install | [beonux-calamares](https://github.com/beonux/beonux-calamares) | Look up the earlier graphical installer. The image of beonux-core brings its own. |
| Desktop | [beonux-plymouth](https://github.com/beonux/beonux-plymouth) | See the Beonux boot splash. |
| Desktop | [beonux-shell](https://github.com/beonux/beonux-shell) | Explore the panel, launcher and controls for the niri desktop. |
| Desktop | [beonux-makiniri](https://github.com/beonux/beonux-makiniri) | Follow the scrolling window manager: a Mac app today, and the start of our own for Beonux. |
| Desktop | [beonux-icons](https://github.com/beonux/beonux-icons) | Browse the icons for the Dusk and Porcelain themes. |
| Desktop | [beonux-fonts](https://github.com/beonux/beonux-fonts) | Get Beonux Sans, its terminal cut and the language fonts. |
| Desktop | [beonux-settings](https://github.com/beonux/beonux-settings) | Find the default shortcuts, terminal settings and session configuration. |
| Desktop | [beonux-ai](https://github.com/beonux/beonux-ai) | Meet the offline assistant, which is off until you turn it on. |
| System | [beonux-decisions](https://github.com/beonux/beonux-decisions) | Read the yes-or-no rules for updates and rollback, and their proofs. |
| Maintenance | [beonux-upgrade](https://github.com/beonux/beonux-upgrade) | Check for an update, try it once and choose which system to keep. |
| Maintenance | [beonux-recovery](https://github.com/beonux/beonux-recovery) | Inspect the EFI recovery tools for boot slots and Btrfs snapshots. |
| Project | [beonux-press](https://github.com/beonux/beonux-press) | Find screenshots, artwork and notes for reviewers. |
| Project | [.github](https://github.com/beonux/.github) | Visit the organization profile and find the community guidelines. |

---

## Capabilities at a glance

| Area | Capability | Status |
| :--- | :--- | :--- |
| A/B UKI rollback | Detects `blessed`, `unblessed (testing)`, and `failed (+0-N)` slots and pins the previous known-good UKI | Verified in unit tests |
| Recovery UKI build | Packages `btrfs`, `cryptsetup`, `erofs`, `dm_verity`, `hid_apple`, and `apple_bce` with zstd level 19 | Verified via dry-run & syntax checks |
| Integrity check | Writes and verifies `beonux-recovery.sha256` alongside `/efi/EFI/Linux/beonux-recovery.efi` | Verified in unit tests |
| Btrfs & LUKS2 chroot | Unlocks LUKS2 and mounts `@`, `@home`, `@var`, and `@ai_models` (`nodatacow`) cleanly | Scripted & dry-run testable |
| Pacman automation | Refreshes the recovery UKI automatically via `90-beonux-recovery.hook` on kernel updates | Packaged in `PKGBUILD` |

---

## Ecosystem comparison

| Tool | Boot medium | Primary recovery target | Preserves `@home` & `@ai_models` |
| :--- | :---: | :---: | :---: |
| `beonux-recovery` | On-disk EFI System Partition | A/B EROFS UKI slots + Btrfs user subvolumes | Yes |
| `cachyos-recovery` | On-disk EFI System Partition | Mutable Btrfs root + Snapper snapshots | Yes |
| `beonux-iso` | External USB flash drive | Bare-metal reinstall or wiped EFI partition | User-controlled |

See [the comparison](docs/COMPARISON.md) for trade-offs and design notes.

---

## Benchmarks

| Scenario | Result | Environment |
| :--- | ---: | :--- |
| Recovery UKI footprint | ~70 MiB target (`zstd -19` initramfs + kernel) | Measure on target EFI partition after `build-recovery-uki.sh` |
| Unit test suite (`make test`) | < 1 s | Local Python 3 `unittest` + staged `DESTDIR` install |

See [how to measure recovery timings and UKI size](docs/BENCHMARKS.md).

---

## Features

### Boot recovery without a USB stick

`build-recovery-uki.sh` generates a self-contained Unified Kernel Image at `/efi/EFI/Linux/beonux-recovery.efi` and registers `/efi/loader/entries/beonux-recovery.conf`. Even when both `/usr` slots or userland configuration break, you can choose **Beonux OS Recovery Environment** in the `systemd-boot` menu.

### Safe A/B rollback and Btrfs inspection

`beonux-recovery slots` reads `systemd-boot` boot-counting suffixes (`+3-0`, `+0-3`) so you can see immediately which UKI is blessed, testing, or failed. `beonux-recovery rollback` pins the previous known-good UKI in `loader.conf` without touching `@home`, `@var`, or `@ai_models` (`/var/lib/ai-models`).

### Hardware-ready initramfs including Apple T2

`mkinitcpio/beonux-recovery.conf` explicitly includes `nvme`, `vmd`, `ahci`, `usb_storage`, `usbhid`, `hid_apple`, and `apple_bce` alongside `btrfs`, `erofs`, `dm_verity`, and `dm_crypt` so internal keyboards and storage work on both AMD Zen 4 desktops and 2019 Intel MacBook Air hardware.

---

## Configuration

Inspect [mkinitcpio/beonux-recovery.conf](mkinitcpio/beonux-recovery.conf) to adjust included kernel modules or compression flags, [efi/beonux-recovery.conf](efi/beonux-recovery.conf) for default kernel command-line parameters, and [pacman/90-beonux-recovery.hook](pacman/90-beonux-recovery.hook) for post-upgrade regeneration.

Environment overrides supported by `bin/beonux-recovery` and `scripts/build-recovery-uki.sh`:

- `BEONUX_EFI_DIR` (default `/efi`)
- `BEONUX_TARGET_ROOT` (default `/mnt/beonux-target`)
- `BEONUX_KERNEL_IMG` (default `/boot/vmlinuz-linux-cachyos`)
- `BEONUX_DRY_RUN=1` (print mutating actions without executing them)

---

## Examples

Refresh the recovery UKI and verify its checksum on a live Beonux installation:

```sh
sudo /usr/libexec/beonux-recovery/build-recovery-uki.sh
beonux-recovery --efi /efi verify
```

Preview an A/B rollback or Btrfs chroot sequence without modifying disks:

```sh
beonux-recovery --efi /efi --dry-run rollback
beonux-recovery --dry-run chroot --device /dev/nvme0n1p3
```

---

## When not to use beonux-recovery

Do not rely on `beonux-recovery` if the EFI System Partition itself has been formatted or physically damaged. In that scenario, boot the external [beonux-iso](https://github.com/beonux/beonux-iso/tree/main) USB image instead.

---

## Development

```sh
make test
```

`make test` checks README structure and local links, validates Bash syntax across all scripts, hooks, and `PKGBUILD`, runs the unit test suite in [tests/test_recovery.py](tests/test_recovery.py), and verifies a staged `DESTDIR` install.

---

## Security

`beonux-recovery` never opens network ports, downloads unsigned code, or modifies `/home` during rollback. `build-recovery-uki.sh` writes to a temporary file before atomically replacing `beonux-recovery.efi`, records a SHA-256 checksum in `beonux-recovery.sha256`, and verifies it immediately.

Report vulnerabilities privately via [SECURITY.md](SECURITY.md).

---

## Documentation

- [Recovery CLI & TUI](bin/beonux-recovery)
- [UKI build script](scripts/build-recovery-uki.sh)
- [Benchmarks & measurement](docs/BENCHMARKS.md)
- [Ecosystem comparison](docs/COMPARISON.md)
- [Contributing](CONTRIBUTING.md)
- [Beonux Wiki](https://wiki.beonux.com/)

---

## Stability guarantees

CLI subcommands (`status`, `slots`, `rollback`, `snapshots`, `install-entry`, `verify`, `repair-boot`, `check-fs`, `chroot`, `menu`) are in `0.0.1` preview and may expand before `1.0.0`.

---

## License

The [MIT licence](LICENSE) covers this repository’s original work. The [Beonux Icons licence](https://github.com/beonux/beonux-icons/blob/main/LICENSE) sets separate terms for artwork.
