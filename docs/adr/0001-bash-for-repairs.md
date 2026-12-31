<!-- SPDX-License-Identifier: MIT OR Apache-2.0 -->

# ADR 0001: The program is written in Bash

- **Status:** Accepted
- **Date:** 2026-12-31, written down after the fact
- **Decided by:** Sebastien Rousseau

## Context

A repair happens when much is broken. The program calls other programs of the system for nearly everything: mounting, unlocking, checking. The update program beside it is written in Rust.

## Decision

One Bash program without a library.

## What follows

- A person can read and change it on the broken computer.
- It works on every processor without a build.
- Bash does not protect from many mistakes. So every line has to run in a test, shellcheck looks at it, and a fuzzer gives it strange names.
