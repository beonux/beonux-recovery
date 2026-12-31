<!-- SPDX-License-Identifier: MIT OR Apache-2.0 -->

# ADR 0002: Go back only to what has passed its trial

- **Status:** Accepted
- **Date:** 2026-12-31, written down after the fact
- **Decided by:** Sebastien Rousseau

## Context

systemd writes into the name of a system how many tries it has left. A person who goes back is already in trouble, and a second system that does not start makes it worse.

## Decision

`rollback` chooses the newest but one of the systems that have passed. If there is none it refuses and says why. `--slot` chooses another one, by name.

## What follows

- The rule is proved on a model in `proofs/`, and a test compares the program with it for every list of up to three systems.
- After a failed first start of a new computer there may be nothing to go back to, and the program says so.
