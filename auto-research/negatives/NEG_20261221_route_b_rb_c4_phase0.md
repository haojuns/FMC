# NEG_20261221_route_b_rb_c4_phase0

- **Date**: 2026-12-21
- **Direction / Candidate ID**: `RB_C4_ZERO_SNAPSHOT_EARLY_EXPERIENCE` (Route B #1 Pick from Opus 5.5 `stage1c_screen`, anchored on ICML 2026 `OSU-NLP-Group/EarlyExperience`, `core_data_collection`: Zero-Snapshot Safe Read Probing & Read-Anchored Shadow Writes on AppWorld)
- **Model & Hardware**: Frozen `Qwen/Qwen2.5-7B-Instruct` (HF rev `a09a35458c702b33eeacc393d103063234e8bc28`, BF16, SDPA, seed 17) on `cityu` NVIDIA A800 80GB PCIe GPU 0
- **Dataset / Environment**: Official `AppWorld v0.2.0` (`dir1_phase0/appworld_root`, 100/100 gold trajectories verified) cross-checked against `osunlp/early-experience` (`appworld/{expert,iwm,reflection}_sft.jsonl`, 11,929 records).
- **Verification**: `8/8` Python scripts `code_lint GUARD_PASS`, `8/8` SHA-256 matched `metrics.json`, `0` truncations across all 162 completed batches, `0` predictor mutations on K3, zero leftover GPU processes (`total_gpu_wall = 29m49.65s`).
- **Artifact Dir**: `auto-research/ideas/route_b_mobicom_2026_core/phase0_rb_c4/` (`PHASE0_RBC4_REPORT.md`, `metrics.json`, `k1_failure_audit.jsonl`, `k2_branch_audit.jsonl`, `k3_outcome_audit.jsonl`)

## Verdict: `KILL_DIRECTION` (K2 Decisively Failed; K1 Incomplete & Trending Low; K3 Passed)

1. **Gate K2 (Snapshot-Dependent Writes + Predictable Reads `>= 75%` of Branch Tokens) — DECISIVE FAIL (`17.95%`)**:
   - Across 30 expert AppWorld trajectories (330 states, 1,179 retained branches, 42,505 code tokens, `0` oracle prefix replay errors):
     - `snapshot_mutating`: **127/1,179 branches (`10.77%`)**, **5,400/42,505 tokens (`12.70%`)**.
     - `predictable_read`: **68/1,179 branches (`5.77%`)**, **2,228/42,505 tokens (`5.24%`)**.
     - `surprising_read`: **984/1,179 branches (`83.46%`)**, **34,877/42,505 tokens (`82.05%`)** (of which 763 triggered Python/API errors before mutating state).
   - Combined `snapshot_mutating + predictable_read = 7,628/42,505 = 17.95%` (`<< 75%` threshold), falsifying the Amdahl bottleneck premise.
2. **Gate K1 (Mutating First-Error Share `>= 40%`) — INCOMPLETE (32/70 at 30-min wall timer), Trending Low (`16.13%`)**:
   - On 32 completed dev tasks (1 success, 31 failures; 3.1% TGC): primary rule found only **5/31 (`16.13%`)** mutating first errors vs 26/31 (`83.87%`) read first errors (22/31 failures never executed a single mutating call; executed-only conditional rate 5/15 = `33.33%`).
3. **Gate K3 (Ungrounded `< 85%` AND Read-Anchored Lift `>= +10 pp`) — PASS (`23.5% -> 41.5%, +18.0 pp`)**:
   - On 200 distinct alternative writes (`0` predictor mutations, mean `1.85` GETs): 5-class accuracy jumped from `47/200 (23.5%)` to `83/200 (41.5%, +18.0 pp)`; binary accuracy jumped `38.5% -> 51.0% (+12.5 pp)`; restricted to the 84 writes reaching HTTP requester: `46/84 -> 64/84 (+21.43 pp)`.

## Lesson Learned (Do Not Revisit)
On open-Python code-action mobile ecosystems like AppWorld, frozen 7B agents overwhelmingly fail during **read/discovery/argument-binding steps** (`~84%`) rather than mutating calls (`~13%–16%`), and ~82% of `EarlyExperience` alternative branches are non-mutating surprising/erroring snippets. While read-anchoring genuinely improves write precondition prediction (`+18 pp`), mutating calls are too small a share of total branching cost to satisfy Amdahl's Law (`f >= 70%`).
