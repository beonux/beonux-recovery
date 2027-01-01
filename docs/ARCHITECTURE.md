# Architecture (`beonux-recovery`)

One Bash program, `bin/beonux-recovery`, and what puts it into a small system of its own that can start when nothing else does.

| File | What it is |
| :--- | :--- |
| `bin/beonux-recovery` | The program: shows the systems on the disk, goes back, checks, opens a shell |
| `scripts/build-recovery-uki.sh` | Builds the recovery system, one file for the start menu, with its checksum |
| `mkinitcpio/` | What goes into that system, and what it starts first |
| `pacman/` | Builds it again after a new kernel |
| `efi/` | The entry in the start menu |

The image of Beonux 0.0.1 has the program and not the recovery system. Until it does, start from a USB stick and run the program there.

## The way back

```mermaid
%%{init: {"flowchart": {"nodeSpacing": 48, "rankSpacing": 76}}}%%
flowchart TB
    DISK["<b>Systems on the disk</b><br/>/efi/EFI/Linux"]:::ingress
    READ["<b>Read the names</b><br/>Passed, on trial, failed"]:::security
    PICK["<b>Choose</b><br/>The passed one before"]:::control
    FILE["<b>loader.conf</b><br/>Written whole or not"]:::storage
    FIRM["<b>Firmware</b><br/>Told if it had a choice"]:::storage
    DISK --> READ
    READ --> PICK
    PICK --> FILE
    FILE --> FIRM
    classDef ingress fill:#E8F0FE,stroke:#1D4ED8,stroke-width:2px,color:#0F172A
    classDef control fill:#FEF3E2,stroke:#9A4A00,stroke-width:2px,color:#0F172A
    classDef security fill:#E7F6EC,stroke:#166534,stroke-width:2px,color:#0F172A
    classDef storage fill:#EEF2F6,stroke:#334155,stroke-width:2px,color:#0F172A
```

Figure 1. How `rollback` chooses - only a system that has passed its trial can
become the one that starts.

**Legend:** blue is what is read, green is a check, amber decides, grey is what
is written. A solid line shows the order.

**Terms & units:** Firmware: the program of the computer that runs before any
system. Trial: the first starts of a new version, which systemd counts.

## Rules that hold

1. `rollback` without `--slot` never chooses a system that has not passed its trial. This is proved on a model in `proofs/`, and a test holds the program to the model.
2. `--slot` takes a name, never a path.
3. `--dry-run` changes nothing.
4. The recovery system is written beside the old one, and takes its place only when it is whole.
5. Nothing here uses the network.

[Decisions](adr) says why it is Bash and why it is a file of its own.
