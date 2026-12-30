# Changelog

All notable changes to this project will be documented in this file.

## [0.0.1] - 2026-12-20

- Remove the copied Lean proofs. They described no code of this repository; the rules for updates are proven in beonux-decisions.
- Initial `v0.0.1` release.
- Open the repair shell on a real Beonux. It asked for four volumes that Beonux does not have, and never opened the system folder. It now closes the disk again too, and refuses a disk without Beonux.
- Add no entry to the start menu for a recovery system that is not on the disk.
- Follow standards v0.0.27. Diagrams say what they show, in light and dark, and a check keeps them so.
- Measure every Python script, also the ones that a test starts, and cover each of their lines with a test. The old check counted three scripts.
