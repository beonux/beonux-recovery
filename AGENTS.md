# Beonux Recovery Agent Instructions

Until the January 1, 2027 launch merge to `origin/main`, keep all release work on `feat/v0.0.1`. Do not increment the release version or merge the launch PR before then.

- **Versioning:** Starts at `0.0.1` and increments by `0.0.1`.
- **Branching:** Work on `feat/v<next-version>`; `main` stays empty until PR merge.
- **Verification:** Always run `make test` after changes.
- **Principles:** Self-contained EFI recovery UKI, zero listening ports, atomic UKI writes with SHA-256 verification, and preserve `@home`, `@var`, and `@ai_models` during rollbacks.
