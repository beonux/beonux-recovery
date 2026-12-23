# Benchmarks & Measurement Guide

`beonux-recovery` keeps no unverified marketing numbers in the repository. Measure your own EFI recovery footprint and boot latency on target hardware with the commands below.

## 1. Recovery UKI Size on EFI System Partition

```sh
sudo /usr/libexec/beonux-recovery/build-recovery-uki.sh
ls -lh /efi/EFI/Linux/beonux-recovery.efi /efi/EFI/Linux/beonux-recovery.sha256
```

With `COMPRESSION="zstd"` and `COMPRESSION_OPTIONS=(-19)` in [mkinitcpio/beonux-recovery.conf](../mkinitcpio/beonux-recovery.conf), a single-kernel recovery UKI typically fits comfortably inside a 1–2 GiB EFI System Partition alongside A/B Beonux UKIs.

## 2. Unit Test & Staged Install Time

```sh
time make test
```

Measures README validation, Bash syntax checks, Python `unittest` cases in [tests/test_recovery.py](../tests/test_recovery.py), and staged `DESTDIR` FHS verification.

## 3. Rollback Latency

```sh
time beonux-recovery --efi /efi --dry-run rollback
```

Pinning the previous known-good slot rewrites only `loader.conf` and completes in milliseconds.
