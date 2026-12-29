# NEG_20261222_track2_fail2prog_phase0

- **Date**: 2026-12-22
- **Direction / Candidate ID**: `TRACK2_FAILURE_TO_PROGRAM_PHASE0` (Offline failure-to-program compiler M1 + online <=2-read evidence-guided executor M2 on bug-fixed Apple `ToolSandbox`, superseding revoked `D2`)
- **Model & Hardware**: Frozen `Qwen3-4B` agent + `Qwen3-8B` user sim + `Qwen3-14B` offline tips teacher on exclusive `cityu` A800 GPU 7 (`code_lint GUARD_PASS`, `22/22` remote unit tests PASS, SHA-256 `57134ecf...` verified, GPU 7 verified `1 MiB, 0%` with `0` leftover processes)
- **Bug Fixes Verified**: `repr(arguments)` (eliminated all 32 spurious `true/false/null` `NameError` crashes), `end_conversation` strictly hidden from Agent, `MAX_MESSAGES=16`, strict `scenario_id` pairing.
- **Artifact Dir**: `auto-research/ideas/ubiquitous_offline_mem_2026/dual_track_v2/exp_track2_phase0/` (`TRACK2_PHASE0_REPORT.md`, `work_p0_v2/`)

## Verdict: `KILL` (`0/29` Active Completions Across All 8 Complete Arms; `Full == M2_only` With `0/50` Differences)

1. **Bug-Fixed Day-1 Still Exhibits `0/35` Active Completions**:
   - Fixing the harness bugs tripled active milestones (`SD 0.283`, `CA 0.146`, `SINGLE_TOOL 0.657`), yet full-task completions stayed `6/50` — ALL `6/6` `INSUFFICIENT_INFORMATION` (`0/35` active `MULTIPLE_TOOL_CALL`).
   - `M1` compiled 5 value-free programs, but `early_bound.json` recorded `order_changing_programs = 0`.
2. **Bug-Fixed Day-2 (`50/50` Paired Across All 8 Primary Arms = 400 Rows)**:
   - `E0` (`0/29` active, `ms=0.4464`, `Act=0.1696`, `dec=197`), `E1` (`0/29`, `0.4597`, `Act=0.1926`, `mine=1`, `dec=218`), `E1_plus` 14B Tips (`0/29`, `0.4414`, `Act=0.1571`, `mine=1`, `dec=210`), `P5` (`0/29`, `0.4494`, `Act=0.1748`, `dec=200`), `G_FRESH` (`0/29`, `0.4509`, `Act=0.1775`, `dec=217`), `M1_only` (`0/29`, `0.4398`, `Act=0.1582`, `dec=207`), `M2_only` (`0/29`, `0.4656`, `Act=0.2026`, `dec=210`, `probes=9`), **`Full (M1+M2)` (`0/29`, `0.4656`, `Act=0.2026`, `dec=210`, `probes=9`)**.
   - **Zero Historical Memory Effect**: `Full` vs `M2_only` had **`0 / 50` differences (`+0.00 pp`, CI `[0.00, 0.00]`)**; `Full - E1 = +1.01 pp [-7.90, +9.10]`; LLM decisions INCREASED `+6.6%` (`197 -> 210`).
   - **Clean Unbugged `E4` Oracle LoRA (`40/50`)**: `13/40` comp (`0/23` active), `ms=0.5039` vs `E0 0.5012` (`+0.27 pp [-3.28, +4.18]`), confirming zero active transfer from Day-1 rejection sampling.

## Lesson Learned (Do Not Revisit)
Even on a completely bug-fixed stateful phone simulator, passive daily failure logs from a `0%`-active-completion 4B on-device agent cannot compile executable procedures that beat a static zero-memory schema executor (`0/50` diff), nor can Oracle LoRA or `FRESH`-style failure graphs rescue a single active multi-step task (`0/29`), while extra precondition probes increase rather than cut LLM turns (`197 -> 210`).
