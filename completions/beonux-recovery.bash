# SPDX-FileCopyrightText: 2026 Sebastien Rousseau and Beonux contributors
# SPDX-License-Identifier: MIT OR Apache-2.0
_beonux_recovery() {
    local word=${COMP_WORDS[COMP_CWORD]}
    COMPREPLY=()
    case ${COMP_WORDS[COMP_CWORD - 1]} in
    --slot) mapfile -t COMPREPLY < <(:) ;;
    --dir) mapfile -t COMPREPLY < <(compgen -d -- "$word") ;;
    --device) mapfile -t COMPREPLY < <(compgen -G "${word:-/dev/}*") ;;
    --efi) mapfile -t COMPREPLY < <(compgen -d -- "$word") ;;
    --root) mapfile -t COMPREPLY < <(compgen -d -- "$word") ;;
    *) mapfile -t COMPREPLY < <(compgen -W 'menu status slots rollback snapshots install-entry verify chroot repair-boot check-fs version --slot --dir --device --efi --root --dry-run --help -h --version -V' -- "$word") ;;
    esac
}
complete -o filenames -F _beonux_recovery beonux-recovery
