# Changelog

All notable changes to this project will be documented in this file.

## [0.0.1] - Unreleased

### Highlights

* **Opens an encrypted Beonux**: started from a USB stick, it unlocks the installed system with your passphrase, so that you can repair it.
* **A rule that is proved**: which installed version to start is decided by a rule that Lean has checked.

### Changes

- Beonux Recovery is under GPL 3.0 or later, as the other Beonux apps are. Its tests and scripts stay under MIT or Apache 2.0.
- `repair-boot` copies the start program from the running Beonux, as the installer does, and says when it could not. It said that all was in order in every case.
- `repair-boot` puts the disk into the start list of the computer again, at the front. All files were there, and the disk could still come after the network and never start.
- `repair-boot` says when no start partition is mounted, and how to find, mount and name it. With `--dry-run` it does not say that something was written.
- The disk is locked again also when you stop at the question for the passphrase.
- `check-fs` unlocks the disk first and locks it again. It could not check an installed Beonux.
- `chroot` and `check-fs` find the disk with your files by themselves. The manual named the wrong partition.
- Without the rights of an administrator, `status`, `slots`, `verify` and `rollback` say so. They said that no version of Beonux was there.
- The menu and every message say in plain words what happened and what to do next. They spoke of slots, UKIs and blessing.
- A full start partition, or a power cut in the middle, leaves the old start menu whole. Going back could write half a file, and then said nothing. Two that run at once write one after the other.
- A wrong passphrase and a disk that cannot be opened name the next step. The program ended with the words of `cryptsetup` and `mount`.
- A key typed before the menu asks is no answer to it. A 2 typed while the start program was refreshed chose another system.
- The code of conduct names an address for a private report.
- It has one name everywhere, also in the menu at the start: Beonux Recovery.
- A release names its parts in a second language too: CycloneDX 1.6 beside SPDX, made from the same list.
- The text of a release has the layout of the organisation: highlights, changes, checksums.
- Every command on the pages is held against the help of the programs, so none of them can get old unseen.
- bash, fish and zsh offer the commands and options on Tab.
- The files of a release are no longer kept in Git. They were old with the next commit.
- [VERIFYING.md](docs/VERIFYING.md) shows how to check a signature, with the keys in `KEYS.asc`. A job builds the development container from nothing and runs every test in it.
- The recovery system is built with the kernel that is installed. Without the one of Beonux, installing the package ended with an error.
- `rollback --slot` takes the name of a system only. A path was written into the settings of the start menu.
- An option without its value is an error with a sentence. `--version` works.
- A manual page, `make install` with a `PREFIX`, `make uninstall`, a recipe for Arch Linux that is tried in a clean container, and a trial of a release.
- The fuzzer gives strange names and words to the program itself. It only knew a table of texts that nothing used; that table is gone, with a report about the repository.
- A check for functions that are hard to read (`make complexity`), of every Rust and Python file. The three that are over a limit may not get worse.
- `rollback` tells the firmware too. After an update that was tried, its choice counted more than the file that was written, and
  the version that failed started again.
- Remove the copied Lean proofs. They described no code of this repository; the rules for updates are proven in beonux-decisions.
- Open the repair shell on a real Beonux. It asked for four volumes that Beonux does not have, and never opened the system folder. It now closes the disk again too, and refuses a disk without Beonux.
- Add no entry to the start menu for a recovery system that is not on the disk.
- Follow standards v0.0.27. Diagrams say what they show, in light and dark, and a check keeps them so.
- Measure every Python script, also the ones that a test starts, and cover each of their lines with a test. The old check counted three scripts.
- Measure the shell programs too: the lines that bash runs, against the lines on which a command begins. Python alone gave 100%, and the program itself was not in that number.
- Keep the menu open when a choice cannot be done. "Verify" without a recovery system ended the whole menu before.
- Take a size and a time out of the README that nobody had measured.
- Prove the rule for the way back with Lean: it never chooses a system that has not passed its trial. A test holds the script to the same rule.
