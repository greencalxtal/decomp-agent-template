# PLAN.md — Strategic Blueprint

Strategic, slow-changing architectural blueprint for `<PROJECT_NAME>`.
**Tactical daily tasks live in [`TASKS.md`](TASKS.md)**, not here. Current build numbers and hashes live in [`docs/STATUS.md`](docs/STATUS.md).

---

## 1. Verified Binary & Hardware Facts

| Item | Value | Notes |
| --- | --- | --- |
| Target / Game ID | `<GAME_ID>` | `<Platform / Region>` |
| Source Image | `<filename>` (`<size> B`) | Local only (`orig/`, gitignored) |
| Primary Binary SHA-1 | `<sha1>` | `<e.g., main.dol / EBOOT.BIN>` |
| Secondary Binary SHA-1 | `<sha1>` | `<e.g., main.rel / module.prx>` |
| Compiler / SDK | `<compiler version>` | `<flags / ABI notes>` |

---

## 2. Definition of "Done"

1. **Reproducible Baseline:** Build system reconstructs target binary byte-for-byte from extracted assembly/artifacts.
2. **Matching / Recompilation Coverage:** `<target %>` functions matched or recompiled cleanly with automated regression checks (`report.json` / test suite).
3. **Symbol Recovery:** `symbols` and `splits` reflect real subsystem names rather than auto-generated placeholders.
4. **Documentation:** `docs/STATUS.md` and `docs/TOOLCHAIN.md` reflect verified ground truth.

---

## 3. Architectural Decisions

Record permanent decisions here (`D1`, `D2`, ...) with rationale so future agent sessions do not re-litigate or undo them.

- **D1 — Toolchain & Build System:** `<e.g., dtk + CodeWarrior under wibo, Ninja build>`
- **D2 — Symbol & Split Strategy:** `<e.g., string xrefs -> RTTI/vtables -> reference symbols -> manual review>`
- **D3 — Verification Gate:** `<e.g., exact SHA-1 match for baseline; objdiff/report.json for C units>`
- **D4 — Git & Branching:** `<e.g., main is the working branch; small atomic commits; never commit game bytes>`

---

## 4. High-Level Phases

- **Phase 0 — Bootstrap & Extraction:** Reproducible extraction script, toolchain setup, `.gitignore`, initial project scaffold.
- **Phase 1 — Byte-Exact Baseline:** Link extracted asm/objects to match retail SHA-1, configure `baseline`/`changes` diffing.
- **Phase 2 — Compiler & Flag Identification:** Version/flag sweep on seed functions; lock settings in `docs/TOOLCHAIN.md`.
- **Phase 3 — Symbolization & Struct Recovery:** Automated xref/vtable/string symbol pass, initial headers.
- **Phase 4 — Subsystem Decompilation / Porting:** Iterative matching/porting by subsystem, tracked via `TASKS.md` lanes.
