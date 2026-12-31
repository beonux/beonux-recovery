# Measurements

`make bench` measures the program with ten systems on the disk, and fails when one call takes more than half a second.

| What | Time | Environment |
| :--- | ---: | :--- |
| Show what is on the disk | 4 ms | Ryzen AI 9 HX 370, 31 December 2026 |
| Choose the way back, without writing | 4 ms | The same |
| The checksum of a recovery system of 70 MB | 54 ms | The same |

Each number is the middle of eleven runs, with the start of Bash in it, and files that are already in memory.

Not measured: the size of the recovery system, and how long it takes to start. The images of Beonux do not contain it yet. To measure them:

```sh
sudo /usr/libexec/beonux-recovery/build-recovery-uki.sh
ls -l /efi/EFI/Linux/beonux-recovery.efi
```
