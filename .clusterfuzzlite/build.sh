#!/bin/bash -eu
# The program itself goes with the target, which starts it.
compile_python_fuzzer fuzz/fuzz_entries.py --add-data "$PWD/bin/beonux-recovery:bin"
zip -q -j "$OUT/fuzz_entries_seed_corpus.zip" fuzz/corpus/entries/*
