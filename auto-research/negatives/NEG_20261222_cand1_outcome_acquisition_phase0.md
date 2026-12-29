# NEG_20261222_cand1_outcome_acquisition_phase0 (NKB-16)

- **Date**: 2026-12-22
- **Direction**: Candidate #1 — Outcome-Aware Wearable Camera Acquisition (`M1` Anticipatory Motion Wake-Up + `M2` Post-Action Settling Termination under `500 ms` wake-up delay and `<= 30%` RGB duty cycle) on `EgoLife A1_JAKE` 240 raw MP4 clips (`48` aligned prior-day questions, `41` unique gold clips, `Qwen2.5-VL-3B-Instruct`)
- **Provenance**: `cityu` exclusive GPU 7 (`1 MiB, 0%` pre/post, `GPU7_ZERO_APPS_CLEAN`), `cand1_phase0_runner.py` SHA-256 `acbcf21f56e8a464fc2db1a09040205492896884a9a3a04bae5634355e74305f` (`provenance_status: OK`, `code_lint: GUARD_PASS` [0 errors, 0 warnings], `22/22` unit tests, `1,295` unique forwards, wall time `655.46 s`, **100% exact Track 1 Lane C parity**: `A0_GoldTextOnly = 28/48`, `A1_Periodic2_V6Parity = 34/48`, `0` mismatches).
- **Verdict**: **HARD KILL** — failed ALL accuracy/oracle/swap gates (`Strict D2`, `Diagnostic D1`, `A2b Continuous 16-frame`, and even `D_AnyVisual_Oracle` union!).

## Core Findings
1. **Blind `5.0%`-Duty-Cycle Periodic Snapshots (`1 frame / 15s`) Already Saturate `100%`-Continuous Video**:
   - `A0_GoldTextOnly` (`0.0%` RGB): `28/48`.
   - `A1_Periodic2_V6Parity` (`2` frames at `7.5s, 22.5s`, `1.67%` capture / **`5.00%` wake-inclusive RGB**): **`34/48`** (`+12.50 pp` vs `A0`, `+10.42 pp` vs `D4_SwapBoth 29/48`).
   - `B1b_Periodic_k4` (`10.0%` RGB) = **`34/48`** (`+0.00 pp`, `3W/3L`); `B1c_Periodic_k6` (`15.0%` RGB) = **`34/48`** (`+0.00 pp`, `1W/1L`).
   - `A2_Continuous_Uniform8` (`100.0%` RGB, `8` frames) = **`32/48`** (`-4.17 pp` vs `A1`).
   - `A2b_Continuous_Uniform16` (`100.0%` RGB, `16` frames) = **`35/48`** (`+1/48 = +2.08 pp`, `3W/2L`, `p=1.0`) — 20× more continuous RGB time yields only +1 question over blind `5.0%` periodic snapshots!
2. **Every Motion-Triggered & Outcome-Aware Policy Lost to Blind Periodic `A1 (34/48)`**:
   - `B2_Motion_FixedTail5s_k2` (`18.3%` RGB): `30/48` (`-8.33 pp`, `1W/5L`).
   - `B2b_Motion_FixedTail5s_k4` (`18.3%` RGB): `32/48` (`-4.17 pp`, `2W/4L`).
   - `B3_Motion_NoTail2s_k2` (`8.3%` RGB): `31/48` (`-6.25 pp`, `2W/5L`).
   - `B4_Motion_TopK_k4` (`10.0%` RGB, retrospective): `31/48` (`-6.25 pp`, `1W/4L`).
   - `C1_Causal_OutcomeAware_k2` (`23.5%` RGB): **`29/48`** (`-10.42 pp`, **`0W/5L`**, `p=0.0625`), tying `D4_SwapBoth` (`29/48`) and scoring **below** its own terminal-swapped control `D3_SwapTerminal_C1_k2` (`30/48`, `C1 - D3 = -1`)!
   - `C1b_Causal_OutcomeAware_k4` (`23.5%` RGB): **`31/48`** (`-6.25 pp`, `1W/4L`).
3. **Even Hindsight Oracles Failed the `+6/48` Gate**:
   - `D1_Oracle_Best5sWindow_k2` (best of 6 windows, mean `31.67/48`): `38/48` (`+4/48 < +6` FAIL).
   - `D2_Oracle_BestInitTerm_k2` (best of 6 init/term pairs, mean `30.83/48`): `38/48` (`+4/48 < +6` FAIL).
   - `D_AnyVisual_Oracle` (union across ALL 12 visual arms `A1, A2, A2b, B1b, B2, C1, W0..W5`): `39/48` (`+5/48 < +6` FAIL).

## One-Line Lesson & Revival Condition
> **NKB-16 (Candidate #1 Outcome-Aware Acquisition):** *On daily egocentric memory clips (`EgoLife` 48 QA), blind `5.0%`-duty-cycle periodic snapshots (`2` frames / 30s = `34/48`) already match `100%`-continuous 16-frame capture (`35/48`, `p=1.0`) and beat every motion-triggered or outcome-aware burst policy (`29–32/48`; causal `C1` loses `0W/5L` and ties swapped pixels), while even the 12-arm union visual oracle misses the `+6/48` headroom gate (`+5/48`).*
> **Revival condition:** do NOT test on general daily life-logging clips; only revisit if targeting **sub-second transient object state-change benchmarks** (e.g., Ego4D Hands-and-Objects / point-of-no-return state transitions) where `0.067–0.2 FPS` periodic snapshots provably fail by `>= 25 pp` AND `EventHOI (2611.09089)` fixed-tail capture also fails by `>= 15 pp`.
