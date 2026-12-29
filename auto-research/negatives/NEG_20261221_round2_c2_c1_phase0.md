# Negative Record: `NEG_20261221_round2_c2_c1_phase0`

- **Date**: 2026-12-21
- **Idea / Route**: Round-2 Survivors `C2` (Occurrence-Aware Cross-App COUNT/SUM with CPU Range Bounds) & `C1` (Provider-Coverage Intervals to Stop Futile Escalation)
- **Track**: MobiCom / UbiComp
- **Stage**: Phase-0 GPU Verification (`cityu` A800 GPUs 0 & 1, `Qwen3-4B` BF16 + `Qwen3-8B` BF16 sensitivity, 12/12 `code_lint GUARD_PASS`, 0 truncations, <1.5% timing drift)
- **Artifacts**: `auto-research/ideas/longterm_mem_2026/round2_phase0_c2_c1/results/metrics.json`, `ROUND2_PHASE0_REPORT.md`
- **Verdict**: **`C2 KILL` | `C1 KILL`**

## Quantified Root Causes (Real Measured A800 GPU Evidence)
1. **`C2` (Occurrence-Aware Cross-App Aggregation) KILLED**:
   - **N5 Gold-Session Diagnostic**: Even with 100% gold supporting sessions (`A0_GoldOracle_Direct`, mean 9,127 tokens), `Qwen3-4B` scored only `1/24 (4.17%)` strict numeric EM (`16.67%` equation-final EM) and `Qwen3-8B` scored only `2/24 (8.33%)`! Strikingly, `A2_Direct_2K` (mean 2,039 tok, `120.8 ms` prefill) beat both `A1_Direct_8K` (`4.17%`, `530.7 ms`) and `A0_GoldOracle` (`4.17%`, `634.6 ms`), reaching `5/24 (20.83%)` (`25.00%` eq EM, `0.2292` F1)!
   - **Grouping Disagreement Gate FAILED**: Held-out mobile `DistinctID` (`A4`) vs `EntityDay` (`A5`) disagreed on only `1/8 (12.50% < 25%)` cases; all 5 strict held-out mobile cases had single-app support; unique wins across English + held-out mobile were `1 / 0` (needed `>=2` each).
   - **Latency / Fallback Gate FAILED**: `A4`/`A5` fell back to full 8K on `37.5%` (English) and `40.0%–62.5%` (mobile) due to missing/ambiguous amounts or units; English `A4/A5` scored `0/24 (0.00%)` strict EM (`4.17%` eq EM); prefill/wall savings vs fastest fixed arm (`A2_Direct_2K`) were negative on prefill (`-22.4%` English, `-28.7%` strict mobile).
2. **`C1` (Provider-Coverage Intervals to Stop Futile Escalation) KILLED**:
   - While `C1_Escalate_StaticManifest` escalated on `14/48 (29.17%)` held-out mobile cases, restricted bound `L` achieved only **`0.79%` wall-time reduction and `-0.03%` prefill reduction** (needed `>=30%`) vs `C1_Escalate_Plain`.
   - `100%` of the tiny wall saving (`739.5 ms` on 1/48 case) came from `event/user.json` profile packaging outside the 6 JSON apps.
   - `C1_OneShot_1K` (`60.2 ms` prefill, `0.2932` F1 overall / `0.3245` complete) already outperformed `C1_OneShot_8K` (`518.9 ms`, `0.2777` / `0.3060`) at `8.6x` faster prefill!

## Crucial Preserved Empirical Discovery
- On `LongMemEval-S` multi-session numeric QA, **9.1K-token raw gold sessions destroy BOTH `Qwen3-4B` (`4.17%` EM) and `Qwen3-8B` (`8.33%` EM)**, while compact `2K` context jumps `5x` to `20.83%` (`4.4x` faster prefill). Similarly on `MobileMem-Struct` (`48` held-out), `1K` beats `4K` and `8K` (`0.3245 > 0.3191 > 0.3060` F1 at `8.6x` faster prefill). Long raw session context actively harms 4B–8B on-device models even when 100% gold!
