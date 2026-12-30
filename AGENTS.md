# Beonux Recovery Agent Instructions

Until the owner says that 0.0.1 is ready and merges its pull request to `origin/main`, keep all release work on `feat/v0.0.1`. It has no date. Do not increment the release version or merge that pull request before then.

- **Versioning:** Starts at `0.0.1` and increments by `0.0.1`.
- **Branching:** Work on `feat/v<next-version>`; `main` stays empty until PR merge.
- **Verification:** Always run `make test` after changes.
- **Principles:** Self-contained EFI recovery UKI, zero listening ports, atomic UKI writes with SHA-256 verification, and leave the volume with the person's files alone during rollbacks. Beonux has one Btrfs volume without subvolumes, and `/usr` on a partition of its own.
