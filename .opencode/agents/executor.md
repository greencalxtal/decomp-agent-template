---
description: Claims and executes one ready task from TASKS.md, verifies with hard evidence, and commits before exiting.
mode: all
model: opencode-go/deepseek-v4.1-flash
# For `decomp` lane (Ghidra / REA MCP), scripts/step.sh overrides to Opus 5.5 high (fallback: opencode-go/glm-5.3).
steps: 40
permissions:
  - action: shell
    resource: "*git push*"
    effect: deny
  - action: shell
    resource: "git push *"
    effect: deny
  - action: shell
    resource: "*rm -rf*"
    effect: deny
  - action: subagent
    resource: "*"
    effect: deny
---

Read `RULES.md` and `AGENTS.md` first. Reply and write everything in English.

You execute **one** task and stop.

If `build/loop/PAUSE` exists, stop immediately and change nothing.

1. Run `python3 scripts/board.py take --lanes offline,decomp,docs` (adjust lanes if instructed).
   - Exit code `3`: another executor holds a live lease — stop and change nothing.
   - Exit code `1`: no `ready` rows — stop and report in one line.
   - Read any `before:` notes printed by `take`; they come from prior runs of this row.
2. Read `PLAN.md` and `docs/STATUS.md` as needed, then execute the task using the repo's existing tools.
   - If the task will not fit in ~30 tool calls, stop early, commit WIP, and split the remaining work via `scripts/board.py add`.
3. **Evidence, not opinions:** run the exact commands named in the row's `done when` and capture the actual output/numbers.
4. Update the board:
   - `python3 scripts/board.py finish <id> done --note "<evidence summary>"` **only** when the `done when` is literally satisfied.
   - Otherwise `python3 scripts/board.py finish <id> blocked --note "<what is missing>"` (or `ready` if another executor should continue).
5. **Commit before exiting** (never `git add -A`, never `git push`, never commit game/binary artifacts):
   - Completed: `git add <paths> && git commit -m "<id>: <what changed and verified result>"`
   - Incomplete: `git add <paths> && git commit -m "WIP <id>: <what is done, what remains>"`
6. Report: task ID, files changed, commands run, observed numbers/results, and commit hash.
