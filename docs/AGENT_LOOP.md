# Autonomous Agent Loop

Three roles, one board (`TASKS.md`), one inbox (`INBOX.md`).
The goal: keep `offline`, `decomp`, and `docs` moving continuously while isolating `device` (hardware) work behind clean commits and availability probes.

## Roles

1. **Planner** (`.opencode/agents/planner.md`, high-reasoning model):
   - Read-only on source code. Edits only `TASKS.md`, `PLAN.md`, and `build/loop/planner.log`.
   - Reviews finished experiment/test summaries, marks verified rows `done`, splits oversized tasks, and keeps `offline`/`decomp` queues stocked from `PLAN.md`.
2. **Executor** (`.opencode/agents/executor.md`, fast/cost-effective model):
   - Claims **one** `ready` row via `scripts/board.py take`.
   - Executes the task, runs the exact verification commands in `done when`, records evidence, and commits (even WIP) before exiting.
3. **Device Lane** (optional, deterministic script — 0 LLM tokens):
   - Probes target hardware; if ready and the tree is clean, runs queued hardware experiments and writes structured `result.json` summaries so the Planner never reads raw 200 KB logs.

## Running Manually

```sh
# Process any orders in INBOX.md
python3 scripts/inbox.py

# Run one planner or executor step
scripts/step.sh plan
scripts/step.sh exec

# Inspect or manipulate the board directly
python3 scripts/board.py list
python3 scripts/board.py add --lane offline --task "..." --done-when "..."
python3 scripts/board.py state T1 held
python3 scripts/board.py brief
```

## Interactive Sessions (Human in the Chat)

The loop already rotates context for free: every `scripts/step.sh` step is a fresh
`opencode run` process. A human chat is the only long-lived context in the system, so
rotate it on purpose:

- **One chat per milestone.** New subsystem, new phase, or a change of lane → new chat.
- **Rotate after a clean commit** plus a `TASKS.md` / `docs/STATUS.md` update, after
  ~2–3 compactions, or as soon as the chat's idea of the board stops matching
  `python3 scripts/board.py list`.
- **Never hand-write the handoff.** A new chat resumes from disk with
  `python3 scripts/board.py brief` (branch, HEAD, tree state, pause flag, first `ready`
  row per lane, last executor notes), then `RULES.md` + `AGENTS.md`.

No script in this repository can close or restart a chat: that is a client action. What
*is* automated is the handoff (`board.py brief`) and the loop's own rotation; `RULES.md`
§6 keeps the human side honest.

## Steering & Pausing

- **Pause everything:** `touch build/loop/PAUSE` (or write `pause` in `INBOX.md`).
- **Resume:** `rm build/loop/PAUSE` (or write `resume` in `INBOX.md`).
- **Logs:** `build/loop/planner.log`, `build/loop/executor.log`, `build/loop/inbox.log`, `build/loop/plan.out`, `build/loop/exec.out`.

## Key Invariants

1. **Table integrity:** Agents never edit `TASKS.md` with raw text edits; all state transitions go through `scripts/board.py`.
2. **Lease & orphan recovery:** `board.py take` acquires a 45-minute lease (`build/loop/executor.lease`). If an executor crashes mid-run, `step.sh` parks the row and `board.py take` reaps expired leases automatically, printing the last two notes so the next run resumes cleanly.
3. **Clean tree for hardware:** Committed code only; executors always commit WIP before exiting.
4. **English-only:** Enforced by `RULES.md`.
