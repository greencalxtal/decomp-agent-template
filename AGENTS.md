# AGENTS.md

Project entrypoint for all AI coding agents (OpenCode, Claude Code, Codex, Antigravity, Cursor, etc.).

**Read [`RULES.md`](RULES.md) first.** It contains the fixed, non-negotiable rules (including **English-only** for all replies, commits, tasks, and docs).

## 1. Document Map (Where Everything Lives)

| File | Purpose | Who edits it | Churn |
| --- | --- | --- | --- |
| [`RULES.md`](RULES.md) | Fixed invariants (language, IP hygiene, evidence, git) | Human only | Rare |
| [`AGENTS.md`](AGENTS.md) | Repo map, build/verify commands, target-specific pitfalls | Human / `docs` tasks | Low |
| [`PLAN.md`](PLAN.md) | Verified binary facts, architecture decisions, high-level phases | Planner / Human | Low |
| [`TASKS.md`](TASKS.md) | Live tactical task board (edited **only** via `scripts/board.py`) | Planner / Executor | High |
| [`docs/STATUS.md`](docs/STATUS.md) | Current hashes, match %, toolchain versions, active blockers | `docs` tasks / Human | Medium |
| [`INBOX.md`](INBOX.md) | Asynchronous human orders for the loop (`scripts/inbox.py`) | Human | As needed |
| [`docs/AGENT_LOOP.md`](docs/AGENT_LOOP.md) | Autonomous planner/executor loop, lanes, and steering | Human / `docs` tasks | Low |

## 2. Project Overview

- **Target:** `<PROJECT_NAME>` (`<GAME_ID / PLATFORM / ARCH>`)
- **Goal:** `<e.g., 100% matching decompilation / static recompilation + native port>`
- **Toolchain:** `<e.g., dtk + CodeWarrior / Ghidra + vitasdk / clang>`

## 3. Build & Verify

```sh
# 1. Extract / verify original assets (never committed)
# python3 scripts/extract.py

# 2. Configure & build
# python3 configure.py
# ninja

# 3. Verify / progress / diff
# ninja progress
# ninja baseline && ninja changes
```

## 4. Repo Map

- `config/` — target configuration, splits, symbols, expected hashes
- `src/` — decompiled / recompiled C/C++ source
- `include/` — shared headers and recovered types
- `scripts/` — build helpers, `board.py`, `inbox.py`, `step.sh`
- `docs/` — `STATUS.md`, `TOOLCHAIN.md`, `AGENT_LOOP.md`, subsystem notes
- `.opencode/agents/` — `planner.md` and `executor.md` definitions

## 5. Reverse Engineering & Verification Split

- **Understanding & naming (REA MCP / Ghidra):** Use the **REA MCP** (`rea_*` tools) when a disassembler/Ghidra session is active for struct recovery, vtable/xref tracing, jump-table inspection, and persisting recovered names/types (`define_native_data_types`, `set_address_name`, `set_comment`). Treat decompiler output as supporting evidence, not ground truth.
- **Exact matching verification:** Always confirm final instruction/byte matching with the build & diff pipeline (`ninja`, `objdiff`, `report.json`, SHA-1 checks).
- Use `scripts/board.py` for all `TASKS.md` mutations; never hand-edit table rows from an agent.
- `<Add target-specific pitfalls here, e.g., linker limits, section padding, hardware constraints>`
