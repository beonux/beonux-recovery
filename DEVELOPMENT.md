# Development (beonux-recovery)

| Command | What it does | Needs |
| :--- | :--- | :--- |
| `make check` | Names, links, versions, diagrams, dependencies, and the syntax of every shell program | Bash 5, Python 3 |
| `make test` | The same, the tests, and an installation under two prefixes | groff for the layout of the manual page |
| `make coverage` | Fails when a line of a Python or shell program never runs in a test | |
| `make bench` | How long the program takes with ten systems on the disk; fails above half a second | |
| `make complexity` | Fails when a Python function gets harder to read | rust-code-analysis-cli 0.0.25 |
| `shellcheck bin/beonux-recovery scripts/*.sh` | Mistakes in our shell programs | shellcheck |
| `ruff check .` | The lint of our Python programs | ruff 0.17.8 |
| `make licences` | Fails when a file does not name its licence | reuse 6.3.0 with chardet |
| `make install DESTDIR=…`, `make uninstall DESTDIR=…` | Puts the files where a package has them, and takes them away. `PREFIX` is `/usr` unless you name another | |
| `make lean` | Checks the proofs about the way back | the Lean that `proofs/lean-toolchain` names |

`.devcontainer/` has all of this but Lean. A job on GitHub builds it from nothing and runs `make test` in it. No test touches the disk, the firmware or the start menu of your computer: programs such as `cryptsetup` are stand-ins, and folders are new ones.

## Releases

`.github/workflows/release.yml` writes the files of a release. A change of it on a `night/` branch or in a pull request, or a start by hand, is a trial: the files stay with the run for a week, the package is built and installed in a clean Arch Linux, and nothing is published. A signed tag whose checks have passed makes a draft, and only the owner publishes it. The same files can be made here:

```sh
for part in source sums; do scripts/release.sh beonux-recovery "$part"; done
```

See `AGENTS.md` for repository rules and versioning (`0.0.1` increments).
