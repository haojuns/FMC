# NEG_20261221_option3_g63_c_v2_phase0

- **Date**: 2026-12-21
- **Direction / Candidate ID**: `G63_C_ROBOT_RETIRE_POLICY` (Route A v2 decisive Phase-0: 20 cycles/task = 40 holdout episodes + 2-tick async prefetch + S1 EE-nearest & S2 visual-kNN multi-trajectory libraries + 5-tick feedback AUROC, `core_model_adaptation` / `core_data_collection`)
- **Model & Hardware**: Frozen `lerobot/smolvla_libero` (HF rev `1611e7bf8e0769ca05e39c7604fdee32a96dd82d`, offline, CUDA graphs + eager vision encoder, EGL multisampling disabled `offsamples=0`, seed `17 + init`, deterministic flow noise `17 + 1000000*task + 1000*init + call`) on `cityu` NVIDIA A800 80GB PCIe GPU 4.
- **Dataset / Simulator**: LIBERO-Spatial Tasks 0 & 1 (`50` initial states/task; calibration `0..2`, held-out scoring `3..22` × 2 tasks = `40` episodes).
- **Verification**: `6/6` Python scripts `code_lint GUARD_PASS`, `8/8` SHA-256 matched `metrics.json`, bit-exact repeat checks passed (`0.0` max abs diff and identical action SHA-256 on init 0 & init 1), zero leftover project processes on GPU 4.
- **Timing Caveat (Logged Verbatim)**: GPU 4 passed strict idle launch checks, then another user's compute process (`zqcai3`) appeared in `16/16` mid-replay snapshots. All gates use full observed numbers with zero time correction or exclusions.
- **Artifact Dir**: `auto-research/ideas/option3_new_frontier_2026/phase0_g63_c_v2/` (`PHASE0_G63C_V2_REPORT.md`, `metrics.json`, `per_episode_results.jsonl`, `selection.json`)

## Verdict: `KILL_OTHER` (2 of 5 Gates Passed; Decisive Feedback-AUROC Collapse)

1. **`gate_bfast_defined` — PASS**:
   - Reference `Ref_10_10_Prefetch`: `31/40` wins (`T0: 17/20, T1: 14/20`), median `106.0` ticks, `44/4862` (`0.905%`) late, `42,580.61 ms` (`528` calls).
   - `Fixed_25_2_Prefetch` (`28/40`, `0.000%` late) and `Fixed_50_2_Prefetch` (`28/40`, `0.019%` late) failed the quality floor on 40 episodes.
   - Strict `B_fast = Fixed_10_2_Prefetch`: **`36/40` wins (`T0: 19/20, T1: 17/20`)**, median `105.0` ticks, `1/4348` (`0.023%`) late, **`22,185.515 ms`** (`465` calls).
2. **`gate_amdahl_vs_bfast` — FAIL (3 of 4 sub-criteria passed; missed `r >= 0.85` by 2.56 pp)**:
   - Causal Oracle `O`: **`39/40` wins (`T0: 20/20, T1: 19/20`)**, median `96.0` ticks, `0.000%` late, **`4,024.378 ms`** (`80` calls, **`5.513×` speedup** over `B_fast`; Task 0 `8.12×`, Task 1 `4.45×`).
   - `s = X/B = 0.99299` (PASS `>= 0.90`), `f = (B - O)/B = 0.81860` (PASS `>= 0.70`), `O/B + 0.03 = 0.21140` (PASS `<= 1/3`), **but `r = (B - O)/X = 0.82439` (FAIL `< 0.85`)**.
3. **`gate_beyond_chunk_expiry` — FAIL (missed by 1.34 pp)**:
   - Signed net active savings at launch ticks `>= 50`: **`8,837.57 / 18,161.14 ms = 48.662%`** (`< 50%`; Task 0 `40.910%`, Task 1 `55.204%`; policy calls `183/385 = 47.532%`).
4. **`gate_m3_visual_knn_not_sufficient` — PASS (with critical `S1` classical-baseline surprise)**:
   - Cheapest qualifying visual k-NN arm `S2_Visual_kNN_Servo_RGB_5cm_or_wrist` (`35/40`, `20` handoffs) cost `13,202.08 ms` (`3.281× O`, `49.465%` savings captured); `S2_Visual_kNN_Servo_RGB_5cm` (`7,505.76 ms`) failed quality (`30/40`).
   - **HOWEVER**, plain classical **`S1_EE_Nearest_Servo_5cm`** (growing multi-path 3D EE-distance library, `0` handoffs, `15/19` T0 + `15/18` T1 = `81.1%` retired) ALREADY passed the full quality floor (`32/40`, `T0: 16/20, T1: 16/20`, `0.000%` late, `103.0` median ticks) at **`6,311.39 ms` (`3.515×` faster than `B_fast`, `1.568× O`, capturing `87.41%` of Oracle savings)** — beating every visual k-NN arm! (Separate acquisition retries: `3,969.35 ms` / `82` calls.)
5. **`gate_feedback_auroc` — DECISIVE FAIL (Complete Collapse Below Random)**:
   - Early 5-tick mean 3D EE tracking error AUROC (failure = positive class) collapsed from `0.7846` (v1 18 single-path episodes) to **below random (`< 0.50`)** on 40 multi-path episodes:
     - `S1_EE_Nearest_NoTakeover` (30 wins / 7 fails): Mean **`0.30476`**, Max `0.31429`
     - `S2_Visual_kNN_NoTakeover_RGB` (28 wins / 9 fails): Mean **`0.39683`**, Max `0.40079`
     - `S2_Visual_kNN_NoTakeover_Frozen` (28 wins / 9 fails): Mean **`0.46825`**, Max `0.49603`

## Lesson Learned (Do Not Revisit 5-Tick EE-Error Feedback Boundary)
Although real multi-cycle VLA policy retirement headroom exists (`5.51×` Oracle, `f = 81.86%`, and plain `S1_EE_Nearest_Servo_5cm` already captures `3.52×` / `87.4%` of savings), early 5-tick 3D EE tracking error is completely non-predictive (`AUROC = 0.305–0.468`) of grasp/placement failure once a multi-trajectory bank selects a geometrically close start state — falsifying G63_C's M1↔M2 adaptive feedback-boundary premise. Any future embodied-retirement attempt would require contact/object-relative visual verification rather than proprioceptive early-tick EE drift, and must beat the strong `3.52×` `S1_EE_Nearest_Servo_5cm` baseline.
