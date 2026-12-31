<!-- SPDX-License-Identifier: MIT OR Apache-2.0 -->

# Plan of beonux-recovery

As of 31 December 2026, for version 0.0.1. Nothing is released yet.

## Done

| Step | What it is | Shown by |
| :--- | :--- | :--- |
| 1 | The program: show, go back, check, open a shell, menu | `make test`, `make coverage` |
| 2 | The rule for the way back, proved on a model | `make lean`, and a test that holds the program to it |
| 3 | The program in the image of Beonux | the image test of beonux-core |
| 4 | `make install` under any prefix, `make uninstall`, a manual page | `make verify-install` |
| 5 | A package for Arch Linux and a trial of a release | [release.yml](../.github/workflows/release.yml) |

## Left

| What | Why it is open |
| :--- | :--- |
| The recovery system in the image | The builder is written and tested with a stand-in for mkinitcpio. Nobody has started the result |
| The repair shell on a real damaged disk | It was tested with stand-ins for the disk programs |
| French | The program speaks English only. beonux-upgrade speaks both |

## What the owner decides

- The release. A signed tag makes a draft, and only the owner publishes it.
- Whether the recovery system comes into the image, which costs room on the start partition.
