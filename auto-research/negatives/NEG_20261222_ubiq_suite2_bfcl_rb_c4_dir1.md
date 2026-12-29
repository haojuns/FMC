# NEG_20261222_ubiq_suite2_bfcl_rb_c4_dir1

- **Date**: 2026-12-22
- **Direction / Candidate ID**: `UBIQ_SUITE2_BFCL_RB_C4_DIR1` (Cross-benchmark re-audit of `RB_C4` zero-snapshot read-anchored writes and `Dir1` live tool-cache staleness on clean-JSON typed mobile/stateful tools outside AppWorld)
- **Model & Hardware**: Frozen `Qwen/Qwen2.5-7B-Instruct` + `Qwen/Qwen3-4B` (BF16, SDPA, seed 17) on `cityu` NVIDIA A800 80GB PCIe GPU 4 (`1,224.2 s` total wall; `0` input clips; `0` leftover GPU processes)
- **Dataset / Environment**: Pinned `Gorilla BFCL v4` multi-turn base (`8` sanity + `40` eval tasks, `159` turns, `229` gold calls, `48/48 = 100%` reference replay parity; `1,248` alternative branches) + Apple `ToolSandbox` local-phone catalog audit (`515` non-RapidAPI iOS scenarios).
- **Artifact Dir**: `auto-research/ideas/ubiquitous_offline_mem_2026/exp_suite2_stateful_tools/` (`SUITE2_TOOLS_REPORT.md`, `metrics.json`, `run.log`)

## Verdict: `KILL_DIRECTION` (AppWorld's K1 Distortion Confirmed, Yet Both `RB_C4` and `Dir1` Still Fail All Primary Gates)

1. **User's AppWorld K1 Distortion Hypothesis CONFIRMED**:
   - In open-Python AppWorld, 7B agents suffered `83.9%` read/syntax first errors (`16.1%` mutator-first). On clean-JSON typed BFCL v4, mutator-first errors jumped **3.8x** to **`62.07%` (`18/29`, 95% CI `[44.44, 79.31]`)** on formatted 7B (and **`55.56%` (`15/27`)** on `Qwen3-4B`)!
2. **Yet `RB_C4` STILL Fails Both K2 (Amdahl Share) and K3 (Strongest No-Read Comparator)**:
   - **Gate K2 FAIL (`30.05% << 75%`)**: `persistent_domain_write` (`29.83%`, `5,202/17,440` tok) + `predictable_read` (`0.22%`, `38` tok) = **`30.05%` (`[22.76, 37.08]`)** (`34.77%` on `Qwen3-4B`). Even crediting ALL reads + session changes + no-ops yields only `65.74%`.
   - **Gate K3 FAIL (`-2.78 pp` vs Deterministic Schema Check)**: Across `180` distinct write attempts, `ReadAnchored_7B` (`67.78%`, `339` extra read calls, `+11,505` prompt tokens) beat `Unaided_7B` (`59.44%`, `+8.33 pp`), **but LOST `-2.78 pp` (`[-10.49, 4.19]`) to zero-GPU `Deterministic_Schema_Check` (`70.56%`, `0` extra reads)**!
3. **`Dir1` (Live Tool Cache Staleness) STILL Fails Decisively**:
   - `Fresh_Exec`, `Unconditional_Recall`, `OneTurn_TTL`, and `Class_Invalidate_On_Write` all scored identical **`4/40 (10.00%)`** (and **`11/40`** under formatted 7B): **`0.00 pp` stale task loss**, hindsight oracle call cut only **`1.06x` (`10/191` hits; `1.05x` formatted)** `<< 1.35x`.

## Lesson Learned (Do Not Revisit)
While AppWorld's Python boilerplate did artificially depress mutator-first errors, moving to clean-JSON typed tools (`BFCL v4`) still falsifies both `RB_C4` (writes stay `~30%` of branch tokens; zero-GPU schema checking beats 339 extra LLM-triggered reads) and `Dir1` (exact read repetition across turns is too sparse at `1.05x–1.06x` ceiling).
