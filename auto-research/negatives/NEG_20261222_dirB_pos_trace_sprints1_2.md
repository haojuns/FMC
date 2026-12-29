# NEG_20261222_dirB_pos_trace_sprints1_2 (NKB-15)

- **Date**: 2026-12-22
- **Direction**: Direction B — Passive Human Positive-Trace Capture, Coverage-per-Byte Compaction (`M1`), and Schema-Grounded Selective Admission (`M2`) on `ToolSandbox` (Sprint 1: 4B & 8B, 46 total arms) + `AndroidControl` Real Human GUI (Sprint 2: `Qwen2.5-VL-3B`, 6 arms)
- **Provenance**:
  - Sprint 1 (`ToolSandbox`): `cityu` exclusive GPU 7 (`1 MiB, 0%` pre/post), `dirB_sprint1_runner.py` SHA-256 `fd8b316132a27bb59364fa68e525c58f233a14dfa42a7eebbd3fc8b9397dcd48` (`provenance_status: OK`, `code_lint: GUARD_PASS`, `19/19` unit tests, `100/100` v2 zero-shot prompt-hash parity, Day-1 LOO polarity `90.0%`, `tau_admit=0.66`, `38` new arms + `8` v2 anchors across `50` Day-2 scenarios).
  - Sprint 2 (`AndroidControl`): `cityu` exclusive GPU 7 (`1 MiB, 0%` pre/post), `android_gui_litmus_runner.py` SHA-256 `839acedd7dd0470d463b29ffcc1e2533e16ef2d036b0f2e65be20a5f8071e373` (`provenance_status: OK`, `code_lint: GUARD_PASS`, `14/14` unit tests, `699/700` real human train traces across `260` apps [`164.8 KB`], `45` held-out test episodes / `168` steps [`25` covered-app / `92` steps, `20` uncovered-app / `76` steps], `534` unique `Qwen2.5-VL-3B` generations in `258.7 s`).
- **Verdict**: **HARD KILL** on BOTH Sprint 1 (`ToolSandbox`, BOTH 4B & 8B fail Opus & Codex gates) AND Sprint 2 (`AndroidControl`, `0/3` gain gates pass; `+0.00 pp` lift).

## Core Findings

### 1. Sprint 1 (`ToolSandbox`, 46 Arms on `Qwen3-4B` & `Qwen3-8B`)
1. **Deadliest Trivial `C1_NaiveTop3_SchemaRemap` Crushed Coupled `M1+M2` on BOTH Models — AND Already Saturated Deployable Seen Stems**:
   - **`Active_MT (29)`**:
     - `4B`: `B0_ZeroShot` = `0/29 (0.2737)` -> `C1_NaiveTop3_SchemaRemap` = **`5/29 (0.7931)`** (`Scram 2/9 = 0.8417`, `INS 11/15`, `4` minefields) vs `C2_M2_Single_Full40` = `3/29 (0.6770)` (`Scram 0/9 = 0.4849`, `INS 8/15`, `7` minefields) vs `C4_M1_Coverage_K10` = `1/29 (0.3510)` vs `B4_RawTop3` = `6/29 (0.6340, Scram 0.3122)`.
     - `8B`: `B5_ZeroShot` = `0/29 (0.4860)` -> `C1_NaiveTop3_SchemaRemap` = **`7/29 (0.7126)`** (`Scram 4/9 = 0.6711`, `INS 11/15`, `4` minefields) vs `C0_RawTop3` = `4/29 (0.5891, Scram 0.2734)` vs `C2_M2_Single_Full40` = `3/29 (0.6422, Scram 1/9 = 0.6236, INS 8/15)` vs `C4_M1_Coverage_K10` = `1/29 (0.5151)`.
   - **Zero Remaining Deployable Headroom on `4B` Seen Stems (`MT_SeenStem`, `n=22`)**:
     - `4B`: `C1_NaiveTop3_SchemaRemap` (`5/22, 0.8129`) **already beat `B1_Oracle_ScrubbedDemo` (`3/22, 0.7648`)**! The remaining `7/7` Oracle completions (`B1_Oracle 10/29`) came exclusively from `MT_UnseenStem (7)` where Day-1 had zero same-stem traces and the Oracle cheated with each task's own scrubbed Day-2 trace (`C1=0/7`, `C2=0/7`, `B4=1/7`).
     - `8B`: `C1` (`7/22, 0.7726`) trailed `B7_Oracle` (`9/22, 0.8317`) by only 2 seen-stem tasks (`4/7` of `B7_Oracle`'s `13/29` also came from `MT_UnseenStem`).
2. **`M1` Coverage-per-Byte (`C4_K{5,10,15}`) Lost to BOTH `C5_Random` (3 seeds) AND `C6_Recency` at EVERY Budget on BOTH Models**:
   - Maximizing `patterns / demo_tokens` greedily favored short single-tool (`ST`) traces, causing catastrophic MT abstention (`K=5: 100%`, `K=10: 72.4%`, `K=15: 48.3%`).
   - `4B` `Active_MT` at `K=10`: `C4` = `1/29 (0.3510)` vs `C5_Random` = `1–2/29 (0.3951–0.4247)` vs `C6_Recency` = `1/29 (0.3925)`.
   - `8B` `Active_MT` at `K=10`: `C4` = `1/29 (0.5151)` vs `C5_Random` = `0–2/29 (0.5206–0.6063)` vs `C6_Recency` = `1/29 (0.5412)`.
3. **Crowded Literature**: `LearnAct` (`arXiv:2504.13805`, 2025) and `Reuse, Rewrite, or Reject` (`arXiv:2610.31712`, Oct 2026) already cover demonstration template reuse, slot rewriting, and selective rejection.

### 2. Sprint 2 (`AndroidControl` Real Human GUI, `Qwen2.5-VL-3B`)
- Across `45` held-out test episodes (`168` steps) backed by `699` real human training traces (`260` apps, `164.8 KB`):
  - **All (`45` eps / `168` steps)**: `G0_ZeroShot` = `33.93%` step / `35.56%` ep; `G1_Random` = `32.14% / 33.89%`; `G2_NaiveNearest` = `33.93% / 35.56%` (`+0.00 pp`, `6W/6L`); `G3_M1M2_GroundedAbstain` (`6/168` admitted) = `33.33% / 35.00%` (`-0.60 pp`); `G3b_M1M2_AppPolarity` (`28/168` admitted) = `33.93% / 35.56%` (`+0.00 pp`, `2W/2L`); `G4_Tips_AWM` = `33.33% / 35.00%` (exact tie with `G3`).
  - **Covered_App (`25` eps / `92` steps)**: `G0` = `33.70%` step / `37.00%` ep; `G2` = `34.78% / 38.00%` (`+1.09 pp`, `p=1.0`, `4W/3L`); `G3` = `32.61% / 36.00%` (`-1.09 pp`); `G3b` = `33.70% / 37.00%` (`+0.00 pp`).
  - **Uncovered_App (`20` eps / `76` steps)**: `G0 = G3 = G3b = G4 = 34.21% / 33.75%`; `G1 = G2 = 32.89% / 32.50%`.
- Root cause: Open-world mobile GUI failures in `Qwen2.5-VL-3B` are live-screen visual grounding & text-input bottlenecks (`0/9` text exact/norm, `55/108` box hits across `G0/G2/G3b`), NOT workflow-memory deficits; text-summarized past human traces provide zero transferable step gain.

## Preserved Positive Scientific Laws (Do Not Lose!)
1. **Concrete Multi-Turn Traces Crush Abstract Procedural Tips on `4B–8B` Models**: `C3_Tips_AWM_Memp` (abstract tips distilled from the exact same human traces) scored **`0/29` MT completions on BOTH `4B (0.3680)` and `8B (0.6744)`**, whereas concrete multi-turn scrubbed traces unlocked `5/29`–`10/29` (`4B`) and `7/29`–`13/29` (`8B`), and Oracle concrete traces sped up `4B` by **`2.11×`** and `8B` by **`1.40×`**.
2. **Public Schema Name Remapping Eliminates API-Rename Drift**: On `MT_ToolNameScrambled (9)`, deterministic schema-name remapping lifted `Top-3` milestone from `0.3122 -> 0.8417 (+53.0 pp, 1/9 -> 2/9)` on `4B` and `0.2734 -> 0.6711 (+39.8 pp, 1/9 -> 4/9)` on `8B` — proving schema-rename drift is a solved 10-line deterministic lookup, NOT a thesis-grade research problem.
3. **Multi-Demo Context Tax**: Achieving `C1`'s deployable gain (`5/29` 4B, `7/29` 8B) inflated agent prefill tokens by **`+42.5%` on `4B` (`272K -> 388K`, `+75.7%` on `Active_MT`)** and **`+65.3%` on `8B` (`268K -> 443K`, `+51.3%` on `Active_MT`)** (and still fell short of Oracle's `1.40×–2.11×` latency reduction).

## One-Line Lesson & Revival Condition
> **NKB-15 (Direction B Sprints 1 & 2):** *Concrete multi-turn human traces decisively beat abstract tips (`C3=0/29` on 4B/8B), yet passive prompt-injection memory banks fail as a MobiCom/MobiSys thesis because (1) on structured tool APIs (`ToolSandbox`), plain `Top-3 + deterministic schema remapping (C1)` beats coupled `M1(coverage/byte) + M2(single-trace abstain)` on both 4B & 8B and already exceeds `B1_Oracle` on 4B seen stems (`5/22 vs 3/22`), while `M1` loses to random/recency at every `K`; (2) on real human GUI traces (`AndroidControl`), past-trace injection yields `+0.00 pp` (`33.93% == 33.93%`) due to live visual-grounding dominance; and (3) `LearnAct (2504.13805)` / `Reuse, Rewrite, or Reject (2610.31712)` crowd template reuse.*
> **Revival condition:** do NOT revive prompt-side demonstration retrieval/pruning; only consider mobile execution/adaptation directions targeting a measured `f >= 70%` on-device bottleneck where simple flat retrieval/remapping provably fails.
