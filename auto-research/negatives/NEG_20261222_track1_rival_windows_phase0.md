# NEG_20261222_track1_rival_windows_phase0

- **Date**: 2026-12-22
- **Direction / Candidate ID**: `TRACK1_RIVAL_WINDOWS_PHASE0` (Offline cross-occurrence rival-comparison bitmask index M1 + query-conditioned shortest-distinction window selector M2 on smart-glasses streams)
- **Model & Hardware**: Frozen `Qwen/Qwen2.5-7B-Instruct` + `BAAI/bge-m3` + `BAAI/bge-reranker-v2-m3` + `OFA-Sys/chinese-clip-vit-base-patch16` + `Qwen/Qwen2.5-VL-3B-Instruct` on exclusive `cityu` A800 GPU 7 (`725.7 s`, `exit_code: 0`, `code_lint GUARD_PASS`, `18/18` unit tests PASS, SHA-256 `e17cd95a...` `provenance_status: OK`, `8/8` archived baseline parity = `0` mismatches, `0` leftover GPU processes)
- **Artifact Dir**: `auto-research/ideas/ubiquitous_offline_mem_2026/dual_track_v2/exp_track1_phase0/` (`track1_phase0_verdict.md`, `track1_phase0_metrics.json`)

## Verdict: `KILL` (`14/18` Gates Failed; Causal Distractor Collapse & Raw-Pixel Decomposition Verified)

1. **`Rival Windows` Lost to Simple Multi-Candidate Retrieval Across All 3 Lanes**:
   - **Lane B (`131` prior-day both-modality)**: `B11 (62/131)` lost to `C1 (65/131, -2.29 pp)`, `C7c (67/131, -3.82 pp)`, `B01` without M1 (`66/131, -3.05 pp`), and permuted rivals `B11_perm_rivals (64/131, -1.53 pp)`. Every hard single-window selector (`B_top 52`, `B_rerank 53`, `B_parent 53`, `B_best2 56`, `B_top_pm1 57`, `B_top_pm2 58`, `B11 62`) lost to multi-candidate Top-5 (`C1 65`, `C7c 67`) because low Top-1 precision causes hard selection to discard rank 2–5 gold hits.
   - **Lane T (`131` transcript-only)**: `T11` lost to `C4 (61/131, -3.05 pp)` and `T01 (63/131, -4.58 pp)`, dropping `-20.00 pp (0W/6L, p=0.031)` on `H_and_T`.
   - **Lane R (`48` raw 30s MP4 clips)**: `R11_ready (17/48)` lost to `V0 (22/48, -10.42 pp)` and `R_bm25_pm1 (24/48, -14.58 pp)`.
2. **Preserved Genuine Causal Mechanisms**:
   - **Single-Rival Distractor Poisoning (`p = 0.0117`)**: On `H (51)`, `CenterAlone` (keeping ONLY the single hit minute, deleting 4 distractors, adding zero neighbors) scored **`37/51 (72.5%) == A9 (37/51)`** vs `C1 (25/51)`. On unclipped `Natural (n=50)`, adding ONE distant lexical rival next to the gold `±1m` window caused **`-18.00 pp` collapse (`34/50 -> 25/50`, `1W/10L`, `p=0.0117`)** (`Natural01-00 = -12.00 pp`, `1W/7L`). On matched-length `Hidden (n=36)`, contiguous neighbors added `+22.22 pp (8W/0L, p=0.0078)` when a rival was present.
   - **Clean `V6` Raw-Video Decomposition (`48` clips)**: `V6 (34/48)` vs `V0 (22/48)` (`+25.0 pp`) split 50/50: `+12.5 pp` gold transcript (`V6_GoldTextOnly = 28/48`) + **`+12.5 pp` real masked pixels (`28 -> 34/48`, `8W/2L`; `+10.42 pp` over swapped `29 -> 34/48`, `6W/1L`)**.

## Lesson Learned (Do Not Revisit)
Do NOT build offline lexical/cue-mask single-window selectors for wearable lifelogs: when Top-1 retrieval precision is low (~11%–13%), ANY hard single-occurrence selector loses to multi-candidate recall even though single distant rivals genuinely poison small readers by `-18.0 pp (p=0.0117)`.
