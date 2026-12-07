#!/usr/bin/env python3
"""The task board in TASKS.md, read and written from the command line.

Usage:
  scripts/board.py list [--lane offline|decomp|device|docs] [--state ready]
  scripts/board.py next [--lanes offline,decomp,docs]
  scripts/board.py can-take [--lanes offline,decomp,docs] [--lease 45]
  scripts/board.py take [--lanes offline,decomp,docs] [--lease 45]
  scripts/board.py finish ID STATE [--note TEXT]
  scripts/board.py state ID STATE
  scripts/board.py add --lane L --task TEXT --done-when TEXT [--id ID]
  scripts/board.py why ID
  scripts/board.py brief [--lanes offline,decomp,docs]
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOARD = ROOT / "TASKS.md"
LOOP = ROOT / "build" / "loop"
LEASE_FILE = LOOP / "executor.lease"
EXEC_LOG = LOOP / "executor.log"

LANES = ("offline", "decomp", "device", "docs")
STATES = ("ready", "doing", "held", "blocked", "done")
ROW_RE = re.compile(
    r"^\|\s*([A-Za-z]\w*)\s*\|\s*(\w+)\s*\|([^|]*)\|([^|]*)\|\s*(\w+)\s*\|"
)


def parse_rows(text: str) -> list[dict]:
    out = []
    for idx, line in enumerate(text.splitlines()):
        m = ROW_RE.match(line)
        if m:
            out.append(
                {
                    "line": idx,
                    "id": m.group(1),
                    "lane": m.group(2),
                    "task": m.group(3).strip(),
                    "done": m.group(4).strip(),
                    "state": m.group(5),
                }
            )
    return out


def format_row(r: dict) -> str:
    task = r["task"].replace("|", "/").replace("\n", " ").strip()
    done = r["done"].replace("|", "/").replace("\n", " ").strip()
    return f"| {r['id']} | {r['lane']} | {task} | {done} | {r['state']} |"


def load_lines() -> list[str]:
    return BOARD.read_text(encoding="utf-8").splitlines()


def save_lines(lines: list[str]) -> None:
    BOARD.write_text("\n".join(lines) + "\n", encoding="utf-8")


def read_lease() -> dict | None:
    if not LEASE_FILE.exists():
        return None
    try:
        return json.loads(LEASE_FILE.read_text(encoding="utf-8"))
    except Exception:
        return None


def lease_alive(lease: dict | None, ttl_minutes: float) -> bool:
    if not lease:
        return False
    ts = float(lease.get("ts", 0))
    return (time.time() - ts) < ttl_minutes * 60.0


def recent_notes(task_id: str, limit: int = 2) -> list[str]:
    if not EXEC_LOG.exists():
        return []
    matches = []
    for line in EXEC_LOG.read_text(encoding="utf-8", errors="replace").splitlines():
        if f" {task_id} " in line or line.startswith(f"{task_id} "):
            matches.append(line)
    return matches[-limit:]


def append_exec_log(task_id: str, state: str, note: str) -> None:
    LOOP.mkdir(parents=True, exist_ok=True)
    ts = time.strftime("%Y-%m-%dT%H:%M:%S")
    clean = note.replace("\n", " ").strip()
    with EXEC_LOG.open("a", encoding="utf-8") as fh:
        fh.write(f"{ts} {task_id} [{state}] {clean}\n")


def next_id(existing: list[dict]) -> str:
    nums = []
    for r in existing:
        m = re.fullmatch(r"T(\d+)", r["id"])
        if m:
            nums.append(int(m.group(1)))
    return f"T{(max(nums) if nums else 0) + 1}"


def set_row_state(task_id: str, new_state: str) -> dict:
    lines = load_lines()
    rows = parse_rows("\n".join(lines))
    for r in rows:
        if r["id"] == task_id:
            r["state"] = new_state
            lines[r["line"]] = format_row(r)
            save_lines(lines)
            return r
    print(f"error: unknown task id '{task_id}'", file=sys.stderr)
    sys.exit(2)


def cmd_list(args: argparse.Namespace) -> int:
    rows = parse_rows(BOARD.read_text(encoding="utf-8"))
    for r in rows:
        if args.lane and r["lane"] != args.lane:
            continue
        if args.state and r["state"] != args.state:
            continue
        print(f"{r['id']}\t{r['lane']}\t{r['state']}\t{r['task']}\t[{r['done']}]")
    return 0


def cmd_next(args: argparse.Namespace) -> int:
    lanes = set(args.lanes.split(","))
    states = set(args.states.split(","))
    rows = parse_rows(BOARD.read_text(encoding="utf-8"))
    for r in rows:
        if r["lane"] in lanes and r["state"] in states:
            print(r["id"])
            return 0
    return 1


def reap_orphans(ttl_minutes: float) -> None:
    lease = read_lease()
    if lease_alive(lease, ttl_minutes):
        return
    lines = load_lines()
    rows = parse_rows("\n".join(lines))
    changed = False
    for r in rows:
        if r["state"] == "doing":
            r["state"] = "ready"
            lines[r["line"]] = format_row(r)
            changed = True
            append_exec_log(r["id"], "ready", "reaped expired doing lease")
    if changed:
        save_lines(lines)
    if LEASE_FILE.exists():
        LEASE_FILE.unlink()


def cmd_can_take(args: argparse.Namespace) -> int:
    lease = read_lease()
    if lease_alive(lease, args.lease):
        return 3
    reap_orphans(args.lease)
    lanes = set(args.lanes.split(","))
    rows = parse_rows(BOARD.read_text(encoding="utf-8"))
    for r in rows:
        if r["lane"] in lanes and r["state"] == "ready":
            return 0
    return 1


def cmd_take(args: argparse.Namespace) -> int:
    lease = read_lease()
    if lease_alive(lease, args.lease):
        print(f"busy: lease held by {lease.get('id')}", file=sys.stderr)
        return 3
    reap_orphans(args.lease)
    lanes = set(args.lanes.split(","))
    lines = load_lines()
    rows = parse_rows("\n".join(lines))
    for r in rows:
        if r["lane"] in lanes and r["state"] == "ready":
            r["state"] = "doing"
            lines[r["line"]] = format_row(r)
            save_lines(lines)
            LOOP.mkdir(parents=True, exist_ok=True)
            LEASE_FILE.write_text(
                json.dumps({"id": r["id"], "ts": time.time()}), encoding="utf-8"
            )
            print(f"id: {r['id']}")
            print(f"lane: {r['lane']}")
            print(f"task: {r['task']}")
            print(f"done_when: {r['done']}")
            for note in recent_notes(r["id"]):
                print(f"before: {note}")
            return 0
    return 1


def cmd_finish(args: argparse.Namespace) -> int:
    r = set_row_state(args.id, args.state)
    lease = read_lease()
    if lease and lease.get("id") == args.id and LEASE_FILE.exists():
        LEASE_FILE.unlink()
    append_exec_log(args.id, args.state, args.note or "no note")
    print(f"{r['id']} -> {r['state']}")
    return 0


def cmd_state(args: argparse.Namespace) -> int:
    r = set_row_state(args.id, args.state)
    print(f"{r['id']} -> {r['state']}")
    return 0


def cmd_add(args: argparse.Namespace) -> int:
    lines = load_lines()
    rows = parse_rows("\n".join(lines))
    task_id = args.id or next_id(rows)
    if any(r["id"] == task_id for r in rows):
        print(f"error: duplicate task id '{task_id}'", file=sys.stderr)
        return 2
    new_row = {
        "id": task_id,
        "lane": args.lane,
        "task": args.task,
        "done": args.done_when,
        "state": "ready",
    }
    insert_at = rows[-1]["line"] + 1 if rows else len(lines)
    if not rows:
        for i, line in enumerate(lines):
            if line.strip().startswith("| ---"):
                insert_at = i + 1
                break
    lines.insert(insert_at, format_row(new_row))
    save_lines(lines)
    print(task_id)
    return 0


def cmd_why(args: argparse.Namespace) -> int:
    notes = recent_notes(args.id, limit=10)
    if not notes:
        print(f"no notes for {args.id}")
        return 0
    for n in notes:
        print(n)
    return 0


def git(*args: str) -> str:
    try:
        res = subprocess.run(
            ["git", *args], cwd=ROOT, capture_output=True, text=True, check=False
        )
    except OSError:
        return ""
    return res.stdout.strip() if res.returncode == 0 else ""


def cmd_brief(args: argparse.Namespace) -> int:
    """One screen of state for a fresh chat: what to do next and where it stopped."""
    rows = parse_rows(BOARD.read_text(encoding="utf-8"))
    branch = git("rev-parse", "--abbrev-ref", "HEAD")
    head = git("log", "-1", "--format=%h %s")
    dirty = [ln for ln in git("status", "--porcelain").splitlines() if ln.strip()]
    paused = (LOOP / "PAUSE").exists()
    print(f"project : {ROOT.name}")
    print(f"branch  : {branch or '?'}  head {head or '?'}")
    print(f"tree    : {'clean' if not dirty else str(len(dirty)) + ' uncommitted path(s)'}")
    print(f"pause   : {'yes (build/loop/PAUSE)' if paused else 'no'}")
    for lane in args.lanes.split(","):
        ready = [r for r in rows if r["lane"] == lane and r["state"] == "ready"]
        if ready:
            print(f"next    : {lane:<7} {ready[0]['id']} {ready[0]['task'][:70]}")
        else:
            print(f"next    : {lane:<7} (nothing ready)")
    doing = [r["id"] for r in rows if r["state"] == "doing"]
    if doing:
        print(f"doing   : {', '.join(doing)}")
    if EXEC_LOG.exists():
        tail = [
            ln
            for ln in EXEC_LOG.read_text(encoding="utf-8", errors="replace").splitlines()
            if ln.strip()
        ][-3:]
        for ln in tail:
            print(f"recent  : {ln}")
    print("start   : read RULES.md + AGENTS.md, then `scripts/board.py take`")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_list = sub.add_parser("list")
    p_list.add_argument("--lane", choices=LANES)
    p_list.add_argument("--state", choices=STATES)

    p_next = sub.add_parser("next")
    p_next.add_argument("--lanes", default=",".join(LANES))
    p_next.add_argument("--states", default="ready")

    p_can = sub.add_parser("can-take")
    p_can.add_argument("--lanes", default="offline,decomp,docs")
    p_can.add_argument("--lease", type=float, default=45.0)

    p_take = sub.add_parser("take")
    p_take.add_argument("--lanes", default="offline,decomp,docs")
    p_take.add_argument("--lease", type=float, default=45.0)

    p_fin = sub.add_parser("finish")
    p_fin.add_argument("id")
    p_fin.add_argument("state", choices=STATES)
    p_fin.add_argument("--note", default="")

    p_st = sub.add_parser("state")
    p_st.add_argument("id")
    p_st.add_argument("state", choices=STATES)

    p_add = sub.add_parser("add")
    p_add.add_argument("--lane", required=True, choices=LANES)
    p_add.add_argument("--task", required=True)
    p_add.add_argument("--done-when", required=True)
    p_add.add_argument("--id")

    p_why = sub.add_parser("why")
    p_why.add_argument("id")

    p_brief = sub.add_parser("brief")
    p_brief.add_argument("--lanes", default="offline,decomp,docs")

    args = ap.parse_args()
    handlers = {
        "list": cmd_list,
        "next": cmd_next,
        "can-take": cmd_can_take,
        "take": cmd_take,
        "finish": cmd_finish,
        "state": cmd_state,
        "add": cmd_add,
        "why": cmd_why,
        "brief": cmd_brief,
    }
    return handlers[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
