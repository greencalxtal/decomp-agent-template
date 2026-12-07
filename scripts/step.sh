#!/bin/bash
# Run one headless planner or executor step for this repository.
# Usage: scripts/step.sh plan|exec|exec-offline|exec-decomp
# Env overrides:
#   DECOMP_PLAN_MODEL         (default: anthropic/claude-opus-5-5; fallback: opencode-go/qwen3.8-flash)
#   DECOMP_EXEC_OFFLINE_MODEL (default: opencode-go/deepseek-v4.1-flash)
#   DECOMP_EXEC_DECOMP_MODEL  (default: anthropic/claude-opus-5-5; fallback: opencode-go/glm-5.3)
set -u

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT" || exit 1
LOOP="$ROOT/build/loop"
mkdir -p "$LOOP"

WHAT="${1:-}"
case "$WHAT" in
  plan)
    MODEL="${DECOMP_PLAN_MODEL:-anthropic/claude-opus-5-5}"
    AGENT="planner"
    LANES=""
    ;;
  exec|exec-offline)
    MODEL="${DECOMP_EXEC_OFFLINE_MODEL:-opencode-go/deepseek-v4.1-flash}"
    AGENT="executor"
    LANES="offline,docs"
    ;;
  exec-decomp)
    MODEL="${DECOMP_EXEC_DECOMP_MODEL:-anthropic/claude-opus-5-5}"
    AGENT="executor"
    LANES="decomp"
    ;;
  *)
    echo "usage: scripts/step.sh plan|exec|exec-offline|exec-decomp" >&2
    exit 2
    ;;
esac

say() { echo "$(date +%Y-%m-%dT%H:%M:%S) $WHAT $*" >> "$LOOP/$WHAT.log"; }

python3 scripts/inbox.py >/dev/null 2>&1 || true

[ -f "$LOOP/PAUSE" ] && { say "paused"; exit 0; }

if [ "$AGENT" = "executor" ] && ! python3 scripts/board.py can-take --lanes "$LANES"; then
  say "nothing to take ($LANES)"
  exit 0
fi

exec 8>"$LOOP/step-$WHAT.lock"
flock -n 8 || { say "busy"; exit 0; }

if [ "$WHAT" = "plan" ]; then
  BRIEF="Run your planner routine: check git status, inspect TASKS.md and recent summaries, update TASKS.md via scripts/board.py, and append to build/loop/planner.log."
else
  BRIEF="One task from lanes [$LANES]. Follow .opencode/agents/executor.md: take one ready row via 'scripts/board.py take --lanes $LANES', verify with hard evidence, commit, and finish."
fi

say "start ($MODEL)"
timeout 2400 opencode run -m "$MODEL" --agent "$AGENT" --auto --archived \
  --title "loop: $WHAT $(date +%H:%M)" "$BRIEF" >> "$LOOP/$WHAT.out" 2>&1
rc=$?
say "end rc=$rc"
exit 0
