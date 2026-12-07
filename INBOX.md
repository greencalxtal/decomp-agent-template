# INBOX.md

Human-to-loop command channel. Write one order per line **below the `---` rule** and save;
`scripts/inbox.py` processes them and logs results to `build/loop/inbox.log`.

## Supported Commands

```text
task <lane> <what to do> | <done when>   Add a new ready row to TASKS.md
hold <ID>                                Reserve a row for yourself (executors skip it)
release <ID>                             Return a held/blocked row to ready
block <ID> <reason>                      Mark a row blocked with a note
drop <ID> <reason>                       Mark a row done with a note
note <text>                              Append a human note to planner.log
pause                                    Create build/loop/PAUSE (stops planner/executors)
resume                                   Remove build/loop/PAUSE
```

Lanes: `offline`, `decomp`, `device`, `docs`.

Examples:

```text
task offline sweep mwcc versions on seed_func | report best compiler version and match % in docs/TOOLCHAIN.md
hold T1
note Pausing hardware experiments until Monday; keep offline and decomp lanes running
```

---
