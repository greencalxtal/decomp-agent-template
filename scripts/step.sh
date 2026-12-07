#!/bin/bash
# Run one headless planner or executor step for this repository.
# Usage: scripts/step.sh plan|exec
# Env overrides: DECOMP_PLAN_MODEL, DECOMP_EXEC_MODEL
set -u

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT" || exit 1
LOOP="$ROOT/build/loop"
mkdir -p "$LOOP"

WHAT="${1:-}"
case "$WHAT" in
  plan) MODEL="${DECOMP_PLAN_MODEL:-opencode-go/deepseek-v4-pro}"; AGENT="planner" ;;
  exec) MODEL="${DECOMP_EXEC_MODEL:-opencode-go/deepseek-v4.1-flash}"; AGENT="executor" ;;
  *) echo "usage: scripts/step.sh plan|exec" >&2; exit 2 ;;
esac

say() { echo "$(date +%Y-%m-%dT%H:%M:%S) $WHAT $*" >> "$LOOP/$WHAT.log"; }

python3 scripts/inbox.py >/dev/null 2>&1 || true

[ -f "$LOOP/PAUSE" ] && { say "paused"; exit 0; }

if [ "$WHAT" = "exec" ] && ! python3 scripts/board.py can-take --lanes offline,decomp,docs; then
  say "nothing to take"
  exit 0
fi

exec 8>"$LOOP/step-$WHAT.lock"
flock -n 8 || { say "busy"; exit 0; }

if [ "$WHAT" = "plan" ]; then
  BRIEF="Run your planner routine: check git status, inspect TASKS.md and recent summaries, update TASKS.md via scripts/board.py, and append to build/loop/planner.log."
else
  BRIEF="One task. Follow .opencode/agents/executor.md: take one ready row via scripts/board.py take, verify with hard evidence, commit, and finish."
fi

say "start ($MODEL)"
timeout 2400 opencode run -m "$MODEL" --agent "$AGENT" --auto --archived \
  --title "loop: $WHAT $(date +%H:%M)" "$BRIEF" >> "$LOOP/$WHAT.out" 2>&1
rc=$?
say "end rc=$rc"
exit 0
