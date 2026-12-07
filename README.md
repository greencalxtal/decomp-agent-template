# decomp-agent-template

Reusable template repository for heavy decompilation, static recompilation, and reverse-engineering projects driven by AI agents.

## Architecture

- **[`RULES.md`](RULES.md)** — Fixed, non-negotiable rules (English-only communication/commits/tasks, IP hygiene, evidence-before-done, git discipline).
- **[`AGENTS.md`](AGENTS.md)** — Universal agent entrypoint (project map, build/verify commands, target pitfalls). [`CLAUDE.md`](CLAUDE.md) points here.
- **[`PLAN.md`](PLAN.md)** — Strategic, slow-changing blueprint (verified binary facts, definition of done, architectural decisions, phases).
- **[`TASKS.md`](TASKS.md)** — Fast-changing tactical execution board, mutated exclusively via [`scripts/board.py`](scripts/board.py).
- **[`INBOX.md`](INBOX.md)** — Asynchronous human-to-loop command channel parsed by [`scripts/inbox.py`](scripts/inbox.py).
- **[`docs/STATUS.md`](docs/STATUS.md)** — Current ground-truth snapshot (hashes, match %, toolchain versions).
- **[`docs/AGENT_LOOP.md`](docs/AGENT_LOOP.md)** — Planner / Executor loop design and steering guide.
- **[`.opencode/agents/`](.opencode/agents/)** — `planner.md` (read-only on code, strong model) and `executor.md` (single-task worker, fast model).

## Quick Start for a New Project

1. Click **Use this template** on GitHub (or `gh repo create <name> --template greencalxtal/decomp-agent-template --private --clone`).
2. Fill in `<PLACEHOLDER>` fields in `AGENTS.md`, `PLAN.md`, and `docs/STATUS.md`.
3. Add initial tasks to `TASKS.md` using `python3 scripts/board.py add ...`.
4. Run `scripts/step.sh plan` / `scripts/step.sh exec` (or wire them to your scheduler/automations).
