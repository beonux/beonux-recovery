# Ecosystem Comparison

`beonux-recovery` adapts the on-disk EFI recovery pattern pioneered by [CachyOS Recovery](https://github.com/CachyOS/cachyos-recovery) to Beonux OS's A/B verified EROFS + Btrfs storage layout.

| Capability | `beonux-recovery` | `cachyos-recovery` | Beonux on a USB key |
| :--- | :--- | :--- | :--- |
| Requires external USB media | No (stored in `/efi`) | No (stored in `/efi`) | Yes |
| A/B UKI boot-count inspection & rollback | Built in (`slots`, `rollback`) | Snapshot-focused | Manual |
| Btrfs subvolume mount (`@`, `@home`, `@var`, `@ai_models`) | Built in (`chroot`, `snapshots`) | Built in | Built in |
| LUKS2 unlock in recovery | Built in (`cryptsetup`) | Built in | Built in |
| Apple T2 keyboard & storage modules (`hid_apple`, `apple_bce`) | Included in `mkinitcpio` config | Upstream kernel dependent | Included in the image |
| SHA-256 manifest verification for recovery UKI | Built in (`verify`) | Manual | `SHA256SUMS` of the image |
| Works when EFI partition is wiped | No | No | Yes |

## Architectural Scope

- **Use `beonux-recovery`** for fast, offline recovery on the machine itself when a kernel, initramfs, bootloader entry, or user subvolume needs repair.
- **Use [beonux-upgrade](https://github.com/beonux/beonux-upgrade)** for normal atomic A/B OS upgrades and manifest verification.
- **Use [Beonux on a USB key](https://github.com/beonux/beonux-core/blob/main/docs/LIVE-ISO.md)** when reinstalling from scratch or recovering a machine whose EFI System Partition has been destroyed.
