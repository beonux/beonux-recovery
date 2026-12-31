#!/usr/bin/env bash
# SPDX-License-Identifier: MIT OR Apache-2.0
# Build and install the self-contained Beonux EFI recovery UKI + SHA-256 manifest
set -euo pipefail

EFI_DIR="${BEONUX_EFI_DIR:-/efi}"
KERNEL_IMG="${BEONUX_KERNEL_IMG:-}"
MKINITCPIO_CONF="${BEONUX_MKINITCPIO_CONF:-/etc/mkinitcpio.d/beonux-recovery.conf}"
CMDLINE="${BEONUX_RECOVERY_CMDLINE:-quiet rd.beonux.recovery=1 loglevel=3}"
OUT_UKI="${EFI_DIR}/EFI/Linux/beonux-recovery.efi"
OUT_SHA="${EFI_DIR}/EFI/Linux/beonux-recovery.sha256"

# Without a name it is the kernel of Beonux, or else the newest one that a package has installed.
if [ -z "$KERNEL_IMG" ]; then
    system="${BEONUX_SYSTEM_ROOT:-}"
    KERNEL_IMG="$(printf '%s\n' "$system"/usr/lib/modules/*/vmlinuz | sort -V | tail -n1)"
    [ ! -f "$system/boot/vmlinuz-linux-cachyos" ] || KERNEL_IMG="$system/boot/vmlinuz-linux-cachyos"
    if [ ! -f "$KERNEL_IMG" ]; then
        echo "There is no kernel here yet. The recovery system is built when one is installed."
        exit 0
    fi
fi

if [ "${BEONUX_DRY_RUN:-0}" = "1" ]; then
    echo "[dry-run] mkinitcpio -c ${MKINITCPIO_CONF} --kernel ${KERNEL_IMG} --uki ${OUT_UKI}"
    echo "[dry-run] sha256sum ${OUT_UKI} > ${OUT_SHA}"
    exit 0
fi

[ "$(id -u)" -eq 0 ] || { echo "Run as root to write ${OUT_UKI}" >&2; exit 1; }
command -v mkinitcpio >/dev/null 2>&1 || { echo "mkinitcpio is required" >&2; exit 1; }

mkdir -p "$(dirname "$OUT_UKI")"
tmp_uki="${OUT_UKI}.tmp"
tmp_cmd="$(mktemp)"
trap 'rm -f "$tmp_cmd" "$tmp_uki"' EXIT
printf '%s\n' "$CMDLINE" > "$tmp_cmd"

mkinitcpio \
    -c "$MKINITCPIO_CONF" \
    --kernel "$KERNEL_IMG" \
    --cmdline "$tmp_cmd" \
    --uki "$tmp_uki"

mv -f "$tmp_uki" "$OUT_UKI"
sha256sum "$OUT_UKI" | awk '{print $1 "  beonux-recovery.efi"}' > "$OUT_SHA"
beonux-recovery --efi "$EFI_DIR" install-entry
beonux-recovery --efi "$EFI_DIR" verify
echo "[build-recovery-uki] Built and verified ${OUT_UKI}"
