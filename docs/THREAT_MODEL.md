# Threat Model (`beonux-recovery`)

What this program could do wrong for a person: start a system that does not work, write where it should not, lose files, or leave a locked disk open.

```mermaid
%%{init: {"flowchart": {"nodeSpacing": 48, "rankSpacing": 76}}}%%
flowchart TB
    EXT["<b>Not trusted</b><br/>Names on the disk, words"]:::ingress
    READ["<b>Strict reading</b><br/>Names only, no paths"]:::security
    CORE["<b>beonux-recovery</b><br/>Runs as root"]:::control
    OUT["<b>Start menu</b><br/>One line changes"]:::storage
    EXT --> READ
    READ --> CORE
    CORE --> OUT
    classDef ingress fill:#E8F0FE,stroke:#1D4ED8,stroke-width:2px,color:#0F172A
    classDef control fill:#FEF3E2,stroke:#9A4A00,stroke-width:2px,color:#0F172A
    classDef security fill:#E7F6EC,stroke:#166534,stroke-width:2px,color:#0F172A
    classDef storage fill:#EEF2F6,stroke:#334155,stroke-width:2px,color:#0F172A
```

Figure 1. Where trust begins - the names of files on the start partition are
read strictly, as anybody with the disk in hand can change them.

**Legend:** blue is what is not trusted, green is a check, amber is what does
the work, grey is what is kept. A solid line is the way of the data.

**Terms & units:** Root: the account that may do everything.

| What could happen | What stands against it | Where that is tested |
| :--- | :--- | :--- |
| It goes back to a system that never worked | Only one that has passed its trial is chosen | `proofs/RecoveryProofs/Rollback.lean`, `tests/test_recovery.py`, `fuzz/fuzz_entries.py` |
| A strange name puts a second line into `loader.conf` | Letters, digits and four signs, and it ends with `.efi` | `tests/test_recovery.py`, `fuzz/fuzz_entries.py` |
| The power goes while the recovery system is written | It is written beside the old one and takes its place in one step | `tests/test_menu.py` |
| A damaged recovery system | `verify` compares it with its checksum | `tests/test_recovery.py` |
| The disk stays unlocked after the repair shell | It is closed again when the shell ends, also after Ctrl C. If that fails the program says so | `tests/test_repair_shell.py` |

## What this does not cover

- The checksum lies beside the file, so it finds damage and not a person who changes both.
- The start partition is not encrypted. Whoever holds the disk can change what is on it; Secure Boot is the answer to that, and it belongs to beonux-core.
- The shell in the installed system can do everything, as it is meant to.

Report a weakness [privately](../SECURITY.md).
