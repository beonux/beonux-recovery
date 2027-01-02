<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Packaging beonux-recovery

For people who make a package for a distribution. Nothing is released yet; the addresses below are those that a release will have. [`pkg/arch`](../pkg/arch/PKGBUILD) has a recipe for Arch Linux. Each release trial builds it in a clean Arch Linux, installs it, asks the program for its version and takes it away again.

There is no recipe for Debian, Fedora, Homebrew or Nix, and no container image, on purpose. Such a package would do harm or nothing:

- The recovery system is built by mkinitcpio, from a hook of pacman. Debian has initramfs-tools and Fedora has dracut, so no recovery system would come of it, and a person would learn that only on the day they need one.
- `rollback` and `slots` read the two systems that Beonux keeps as `EFI/Linux/beonux-*.efi`. Elsewhere there are none.
- `repair-boot` copies the start program from the start partition of a running Beonux, and never from `/usr`. Without a running Beonux it leaves the one on the disk alone. `bootctl install` runs before that, for the entry in the firmware, and the files that it copies are replaced.

Whoever ports Beonux itself to another base finds what has to change in [ARCHITECTURE.md](ARCHITECTURE.md).

## What you take

| File | What it is |
| :--- | :--- |
| `beonux-recovery-VERSION.tar.gz` | The source, as Git has it at the tag. There is nothing to compile |
| `beonux-recovery-VERSION.spdx.json` | Every file with its checksum |
| `beonux-recovery-VERSION.cdx.json` | The same list as CycloneDX 1.6, for programs that read that |
| `PKGBUILD` | The recipe, with the checksum of this release |
| `SHA256SUMS` | The checksums of all of them |

## Check where it comes from

The owner's signature, the checksums and the build on GitHub can each be checked: [VERIFYING.md](VERIFYING.md) shows how, and [KEYS.asc](../KEYS.asc) has the keys.

## Licence

The program is under `GPL-3.0-or-later`, the tools around it, such as tests and scripts, under `MIT OR Apache-2.0`. The texts are in `LICENSES/`.

## Where the files go

```sh
make install DESTDIR=/the/folder/of/your/package
```

| File | Why there |
| :--- | :--- |
| `/usr/bin/beonux-recovery` | The program |
| `/usr/libexec/beonux-recovery/build-recovery-uki.sh` | Builds the recovery system |
| `/usr/share/beonux-recovery/loader-entry.conf` | An example of the entry in the start menu |
| `/usr/share/man/man8/beonux-recovery.8` | The manual page |
| `/usr/share/bash-completion/completions/`, `/usr/share/fish/vendor_completions.d/`, `/usr/share/zsh/site-functions/` | What each shell offers on Tab |
| `/usr/share/licenses/beonux-recovery/` | The licences |
| `/etc/mkinitcpio.d/beonux-recovery.conf` | What goes into the recovery system. A person may change it |
| `/usr/lib/initcpio/hooks/` and `install/` | The two parts for mkinitcpio |
| `/usr/share/libalpm/hooks/90-beonux-recovery.hook` | Builds the recovery system again after a new kernel |

The first six rows follow `PREFIX`. mkinitcpio and pacman look for the last three only where they are, so those stay there and get the prefix written into them. `make verify-install` compares an installation with this list under two prefixes, and looks that `make uninstall` leaves nothing behind.

The hook of pacman builds the recovery system as soon as the package is installed, and needs a kernel for that. A distribution that does not want this leaves the hook out.

## Tests

`make test-package` needs only Bash. `make test` needs Python 3 and Git as well. Neither needs a network, root or a disk.
