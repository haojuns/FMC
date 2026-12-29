# NEG_20261222_dirA_interference_admission_litmus (NKB-14)

- **Date**: 2026-12-22
- **Direction**: Direction A — Query-Time Interference-Aware Evidence Admission & Isolated Non-Rival Partitioning on `EgoLife A1_JAKE` Lane B (`131` prior-day queries, `Qwen2.5-7B-Instruct`)
- **Provenance**: `cityu` exclusive GPU 7 (`1 MiB, 0%` pre/post), `dirA_litmus_runner.py` SHA-256 `413ada0f6fc2146dc18b79fe80d29299af7595510292406f11f649af469ca01f` (`provenance_status: OK`, `code_lint: GUARD_PASS`, `14/14` unit tests, wall time `232.7 s`, `0/0` archive parity mismatches across all 7 anchors: `C1=65/131`, `C1_H=25/51`, `C7c=67/131`, `C7c_H=28/51`, `A9=78/131`, `A9_H=37/51`, `CenterAlone=37/51`).
- **Verdict**: **HARD KILL (`0/22` candidates passed)**.

## Core Findings
1. **Single-Pass Subtractive Rivalry Eviction (`A1`) Ties Random Eviction (`A2`) and Loses Badly to `C7c`**:
   - `A1_SinglePass_RivalryEvict` (`tau=0.20`): `47/131` on `C1` (`-15.27 pp, p=0.0022`) and `53/131` on `C7c` (`-10.69 pp, p=0.0125`), tying matched-budget `A2_RandomEvict_Control` identically (`+0.00 pp`, `2W/2L` on `C1`, `3W/3L` on `C7c`, `p=1.0`). Even `A1_SemanticBGE` scored `54/131` / `56/131`, and `tau=0.35` scored `58/131` / `61/131` (all `< C7c 67/131`).
   - Root cause: `68.6%` (`35/51`) of retrieval hits in `H` sit at ranks 2–5, so anchor-relative eviction deletes true evidence as often as rivals.
2. **Recall-Preserving Isolated Multi-Pass & Cascades (`A3/A4/A5`) Also Lose to `C7c (67/131)`**:
   - Best isolated multi-pass (`A3_Iso_pm1_MaxMargin_C7c`): `62/131 (-3.82 pp)` while increasing total prefill tokens `+177.8%` (`4,785` vs `1,723` tok/q).
   - Best `±0` isolated (`A4_Iso_pm0_MaxMargin_C1`): `63/131 (-3.05 pp)`. Contiguity `±1m` did not consistently beat `±0` inside isolated windows (`-2.29 pp` on `C1`, `+0.76 pp` on `C7c`).
   - Best 2-pass cascade (`A3_Cascade_2Pass`): `54–58/131 (-6.9 to -9.9 pp)`.
   - Best hybrid 2-pass (`A5_RivalrySplit_2Pass_ContrastivePool_C7c`): `66/131 (-0.76 pp, 14W/15L, p=1.0)` at `+42.7%` higher total tokens than `C7c`.
3. **Mechanistic X-Ray — Law 1b (Isolated Overconfidence Wall)**:
   - Although `Oracle_GoldIsoEpisode_C1` reaches `36/51` (`70.6%`) on `H` (`76/131` overall), the frozen 7B reader is uncalibrated and overconfident when reading isolated distant rivals:
     - On `C1` (`H=51`, `105` wrong distant episodes): gold mean logit margin `8.67` vs wrong rival mean `7.24` — a wrong isolated rival produces a **strictly higher logit margin** than the gold episode on **`22/45 (48.9%)`** of comparable `H` queries!
     - On contrastive log-probability lift (PMI): gold mean `6.35` vs wrong rival mean `6.12` — a wrong isolated rival beats gold PMI on **`27/45 (60.0%)`** of comparable `H` queries (`21/39 = 53.8%` on `C7c`)!
4. **Honest Raw-Denominator `f` Fails the Flagship Bar**:
   - `f_raw_H`: `12/26 = 46.15%` (`C1`), `9/23 = 39.13%` (`C7c`).
   - `f_raw_all_131`: `13/66 = 19.70%` (`C1`), `11/64 = 17.19%` (`C7c`).
   - `f_gold_iso_all_131`: `11/66 = 16.67%` (`C1`), `6/64 = 9.38%` (`C7c`).

## One-Line Lesson & Revival Condition
> **NKB-14 (Direction A):** *Query-time anchor-relative rivalry eviction ties random eviction (`0.00 pp`, `p=1.0`) when 68.6% of hits sit at ranks 2–5, and isolating rival episodes into separate prefills cannot recover `CenterAlone` (`62–66/131 < C7c 67/131`) because a small 7B reader is overconfident on isolated lexical rivals (`48.9%` beat gold logit margin; `60.0%` beat gold PMI lift), while raw-denominator `f` on EgoLife Lane B is only `9.4%–17.2%`.*
> **Revival condition:** only with (a) a calibrated cross-episode verifier / trained evidence-support scorer whose isolated wrong-rival false-high rate drops `< 15%`, AND (b) a target benchmark/setting where raw-denominator interference `f >= 50%` (not `9.4%–17.2%`).
