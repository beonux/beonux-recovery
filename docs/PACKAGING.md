<!-- SPDX-License-Identifier: MIT OR Apache-2.0 -->

# Packaging beonux-recovery

For people who make a package for a distribution. Nothing is released yet; the addresses below are those that a release will have. [`pkg/arch`](../pkg/arch/PKGBUILD) has a recipe for Arch Linux. Each release trial builds it in a clean Arch Linux, installs it, asks the program for its version and takes it away again.

There is no recipe for Debian, Fedora, Homebrew or Nix, and no container image, on purpose: the program repairs the partitions of Beonux, which is made of Arch packages, and it would find nothing to repair elsewhere.

## What you take

| File | What it is |
| :--- | :--- |
| `beonux-recovery-VERSION.tar.gz` | The source, as Git has it at the tag. There is nothing to compile |
| `beonux-recovery-VERSION.spdx.json` | Every file with its checksum |
| `PKGBUILD` | The recipe, with the checksum of this release |
| `SHA256SUMS` | The checksums of all of them |

## Check where it comes from

The tag is signed with the owner's key. The keys that count are those of [the owner's account on GitHub](https://github.com/sebastienrousseau.keys).

```sh
git tag -v v0.0.1
sha256sum -c SHA256SUMS
gh attestation verify beonux-recovery-0.0.1.tar.gz --repo beonux/beonux-recovery
```

The last line asks GitHub whether our release workflow built the file.

## Licence

`MIT OR Apache-2.0`, both in `LICENSES/`.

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
| `/usr/share/licenses/beonux-recovery/` | The licences |
| `/etc/mkinitcpio.d/beonux-recovery.conf` | What goes into the recovery system. A person may change it |
| `/usr/lib/initcpio/hooks/` and `install/` | The two parts for mkinitcpio |
| `/usr/share/libalpm/hooks/90-beonux-recovery.hook` | Builds the recovery system again after a new kernel |

The first five follow `PREFIX`. mkinitcpio and pacman look for the last three only where they are, so those stay there and get the prefix written into them. `make verify-install` compares an installation with this list under two prefixes, and looks that `make uninstall` leaves nothing behind.

The hook of pacman builds the recovery system as soon as the package is installed, and needs a kernel for that. A distribution that does not want this leaves the hook out.

## Tests

`make test-package` needs only Bash. `make test` needs Python 3 and Git as well. Neither needs a network, root or a disk.
