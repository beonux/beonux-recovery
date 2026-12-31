<!-- SPDX-License-Identifier: MIT OR Apache-2.0 -->

# What beonux-recovery takes from others, and why

`make check` compares the second and third table with the files of the repository: a new dependency without a reason fails, and so does a line about one that is gone. A new one also needs the owner's yes, by name.

## On the computer

The program has no library. It calls these, all of which Beonux has:

| What | Needed for |
| :--- | :--- |
| Bash 5 | the program itself |
| coreutils, findutils, grep, gawk | reading names, writing files, checksums |
| systemd (`bootctl`) | telling the firmware, and writing the start program again |
| btrfs-progs | checking the disk |
| cryptsetup | unlocking it |
| util-linux | mounting it, and `lsblk` and `blkid` in the recovery system |
| mkinitcpio | building the recovery system. The image of 0.0.1 does not do that |

## For tests and proofs

| Name | Version | Why |
| :--- | :--- | :--- |
| `gcr.io/oss-fuzz-base/base-builder-python` | by digest | Builds the fuzz target for ClusterFuzzLite |
| `google/clusterfuzzlite` | by commit | Runs the fuzz target on each pull request |
| `leanprover/lean-action` | by commit | Checks the proofs with Lean |
| `rust-code-analysis-cli` | 0.0.25 | Measures how hard a function is to read |
| `ubuntu` | 26.04, by digest | The development container |
| `archlinux` | by digest | A trial of the package, in CI only |

`ruff`, in `.github/ruff.txt` with its checksum, checks our Python in CI.

`reuse` 6.3.0 with `chardet` 7.8.0 looks in CI that every file names its licence. Both, and what they need, are in `.github/reuse.txt` with their checksums.

## For CI and releases

| Name | Version | Why |
| :--- | :--- | :--- |
| `actions/checkout` | by commit | Fetches the source |
| `actions/upload-artifact` | by commit | Keeps the files of a release with the run |
| `actions/download-artifact` | by commit | Hands them to the next job |
| `actions/attest-build-provenance` | by commit | Signs who built the files of a release |
| `github/codeql-action` | by commit | Looks for weaknesses, and takes the reports of the other scanners |
| `ossf/scorecard-action` | by commit | Measures how this repository is kept |
