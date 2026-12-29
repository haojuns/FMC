# NEG_20261222_ubiq_suite1_rb_c5_gui

- **Date**: 2026-12-22
- **Direction / Candidate ID**: `UBIQ_SUITE1_RB_C5_GUI` (Cross-benchmark re-audit of `RB_C5` Back-reversible speculative GUI probing and `AndroidWorld` screen aliasing outside AppWorld)
- **Model & Hardware**: Frozen `Qwen/Qwen2.5-VL-3B-Instruct` (BF16, SDPA, seed 17) on `cityu` NVIDIA A800 80GB PCIe GPU 3 (`226.75 s` scored run; `0` truncations; `0` leftover GPU processes)
- **Dataset / Environment**: Official `AndroidControl` shard-0 test prefix (`46` whole episodes, `260` actions, `170` clicks, `165` mapped clicks; `18` project dev IDs verified in train and excluded) + `SeerRay-Lab/Android-World-Eval` (`464` rollouts, `5,050` turns).
- **Artifact Dir**: `auto-research/ideas/ubiquitous_offline_mem_2026/exp_suite1_gui/` (`SUITE1_GUI_REPORT.md`, `metrics.json`, `cleanup.log`)

## Verdict: `KILL_DIRECTION` (`RB_C5` Decisively Falsified on Real Smartphone GUI Traces)

1. **Bimodality Exists, But Safe Probe Rescues Collapse to Zero**:
   - Click mapping hit `165/170` (`97.06%`, 95% CI `[94.34, 99.43]`); `74.12%` (`126/170`) of screens had repeated clickable labels (`36.36%` on demonstrated target); bimodal clicks (`top-2` each `>= 0.20`) occurred on `37/165` (`22.42%`, `[15.38, 29.83]`).
   - Baseline step / mapped-click accuracy: `Lexical_BM25_Node` `29.70%` (`49/165`, `1/46` eps), `Direct_Greedy_3B` `52.12%` (`86/165`, `1/46` eps), `PreTap_Verifier_3B` `59.39%` (`98/165`, `2/46` eps; `+7.27 pp` over Direct).
   - At exact `15%` probe budget (`39/260` slots), ALL three probe selectors (`Random`, `Raw_Token_Entropy`, `Distinct_Widget_Top2_Margin`) rescued **`0/39` low-risk clicks (`+0.00 pp`)** and **`0/46` episodes (`+0.00 pp`)**.
   - Even a **hindsight low-risk oracle** rescued only **`1/165` clicks (`+0.61 pp`) and `0` complete episodes**; even removing risk restrictions completely rescued `18/165` clicks and **`0` complete episodes**!
2. **Low Observed Mutability & Zero Back-Probing Patterns**:
   - Dual-coder pre-tap triage flagged `persistent_change` (`2.69%`, `7/260`) + `external_commitment` (`2.31%`, `6/260`) = **`5.00%` (`13/260` steps, `23.91%` episodes)**, `unknown` `53.85%`, and **`0` consecutive `tap -> Back -> tap` triples**.
3. **AndroidWorld-Eval Exact Screen Aliasing Is Negligible**:
   - Exact-pixel opposite-reward aliasing = **`6/5,050` turns (`0.12%`, `[0.00, 0.32]`)**, with **`0/17`** shared exact `(screen, action)` groups having opposite final rewards (`48/5,050 = 0.95%` exact union alias turns).

## Lesson Learned (Do Not Revisit)
Leaving AppWorld for real Android GUI datasets does NOT rescue Back-reversible speculative UI probing (`RB_C5`) or screen-aliasing state disambiguation. Smartphone GUI episode failures are dominated by multi-step non-click/planning errors and ambiguous semantic targets, not safe reversible single-click slips.
