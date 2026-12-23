# Beonux Recovery Agent Instructions

- **Versioning:** Starts at `0.0.1` and increments by `0.0.1`.
- **Branching:** Work on `feat/v<next-version>`; `main` stays empty until PR merge.
- **Verification:** Always run `make test` after changes.
- **Principles:** Self-contained EFI recovery UKI, zero listening ports, atomic UKI writes with SHA-256 verification, and preserve `@home`, `@var`, and `@ai_models` during rollbacks.
