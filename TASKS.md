# TASKS.md

Tactical execution board for the autonomous loop.
**Agents must read and edit this table only through `scripts/board.py`** so rows never become malformed.

## Lanes

- **`offline`** — C/C++ matching, scripts, build/test tooling. Safe to run in parallel with hardware.
- **`decomp`** — Ghidra / disassembly analysis, symbol recovery, struct definitions.
- **`device`** — Hardware/emulator-only experiments (one at a time, gated on device availability).
- **`docs`** — `PLAN.md`, `docs/STATUS.md`, `docs/TOOLCHAIN.md`, summaries.

## States

- `ready` — Available for an executor to claim via `scripts/board.py take`.
- `doing` — Currently leased by an executor (45 min default lease).
- `held` — Owned by the human; never taken or reaped by executors.
- `blocked` — Waiting on a dependency, decision, or human action (see below).
- `done` — Verified against its literal `done when` condition with recorded evidence.

| id | lane | task | done when | state |
| --- | --- | --- | --- | --- |
| T1 | offline | Configure target extraction script and verify retail SHA-1 | `scripts/extract.py` runs idempotently and prints matching SHA-1 for all target binaries | ready |
| T2 | docs | Fill in `PLAN.md` §1 verified binary facts and `AGENTS.md` build commands | `PLAN.md` and `AGENTS.md` contain actual target IDs, hashes, and working build commands | ready |

## Blocked on you

- `<List items requiring human action, e.g., hardware unlock, destructive save deletion, or design sign-off.>`
