#!/usr/bin/env python3
"""Process human orders written below '---' in INBOX.md."""
from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INBOX = ROOT / "INBOX.md"
LOOP = ROOT / "build" / "loop"
INBOX_LOG = LOOP / "inbox.log"
PLANNER_LOG = LOOP / "planner.log"
PAUSE_FILE = LOOP / "PAUSE"
BOARD_PY = ROOT / "scripts" / "board.py"


def log(msg: str) -> None:
    LOOP.mkdir(parents=True, exist_ok=True)
    ts = time.strftime("%Y-%m-%dT%H:%M:%S")
    with INBOX_LOG.open("a", encoding="utf-8") as fh:
        fh.write(f"{ts} {msg}\n")


def run_board(*args: str) -> tuple[int, str]:
    proc = subprocess.run(
        [sys.executable, str(BOARD_PY), *args],
        cwd=ROOT,
        text=True,
        capture_output=True,
    )
    out = (proc.stdout + proc.stderr).strip()
    return proc.returncode, out


def handle_line(line: str) -> None:
    parts = line.split(None, 2)
    cmd = parts[0].lower()

    if cmd == "pause":
        LOOP.mkdir(parents=True, exist_ok=True)
        PAUSE_FILE.touch()
        log("pause -> created PAUSE")
    elif cmd == "resume":
        if PAUSE_FILE.exists():
            PAUSE_FILE.unlink()
        log("resume -> removed PAUSE")
    elif cmd == "hold" and len(parts) >= 2:
        rc, out = run_board("state", parts[1], "held")
        log(f"hold {parts[1]} (rc={rc}): {out}")
    elif cmd == "release" and len(parts) >= 2:
        rc, out = run_board("state", parts[1], "ready")
        log(f"release {parts[1]} (rc={rc}): {out}")
    elif cmd == "block" and len(parts) >= 2:
        reason = parts[2] if len(parts) > 2 else "blocked by human"
        rc, out = run_board("finish", parts[1], "blocked", "--note", reason)
        log(f"block {parts[1]} (rc={rc}): {out}")
    elif cmd == "drop" and len(parts) >= 2:
        reason = parts[2] if len(parts) > 2 else "dropped by human"
        rc, out = run_board("finish", parts[1], "done", "--note", reason)
        log(f"drop {parts[1]} (rc={rc}): {out}")
    elif cmd == "note" and len(parts) >= 2:
        LOOP.mkdir(parents=True, exist_ok=True)
        ts = time.strftime("%Y-%m-%dT%H:%M:%S")
        text = line.split(None, 1)[1]
        with PLANNER_LOG.open("a", encoding="utf-8") as fh:
            fh.write(f"{ts} HUMAN_NOTE: {text}\n")
        log(f"note -> planner.log: {text}")
    elif cmd == "task" and len(parts) >= 3:
        lane = parts[1].lower()
        rest = parts[2]
        if "|" in rest:
            task, done_when = [x.strip() for x in rest.split("|", 1)]
        else:
            task, done_when = rest.strip(), "verified with command output in note"
        rc, out = run_board("add", "--lane", lane, "--task", task, "--done-when", done_when)
        log(f"task {lane} (rc={rc}): {out}")
    else:
        log(f"ignored unknown/malformed line: {line}")


def main() -> int:
    if not INBOX.exists():
        return 0
    text = INBOX.read_text(encoding="utf-8")
    marker = "\n---\n"
    if marker not in text:
        if text.rstrip().endswith("---"):
            return 0
        return 0
    head, tail = text.split(marker, 1)
    orders = [ln.strip() for ln in tail.splitlines() if ln.strip()]
    if not orders:
        return 0
    for order in orders:
        handle_line(order)
    INBOX.write_text(head + "\n---\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
