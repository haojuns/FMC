# 负样本与失败路线沉淀：`NEG_20261207_2026-12_P3_DayNightServeAdapt_pilot`

- **日期**：`2026-12-07`
- **关联 Idea / 路线**：`2026-12_P3_DayNightServeAdapt` / `pilot`
- **源头论文与轨道**：`UDS (ICML 2026, gfyddha/UDS)` ｜ `MobiCom`
- **失败阶段**：`pilot`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `True`
- `kill_condition_triggered`: `True`
- `latency_source`: `measured_gpu`
- `kv_bytes_read_frac`: `{"axis": "nighttime_gpu_wall_clock_frac", "unit": "ratio_of_measured_gpu_seconds", "baseline": 1.0, "method": 0.976359, "entropy_r2": 0.934462, "random_r2": 0.909697}`
- `delta_summary`: `{"p307_r2_minus_uds_gram_r1_exact": 0.0187, "p307_r2_minus_entropy_r2_exact": 0.0, "p307_r2_minus_random_r2_exact": 0.0187, "p307_r1_minus_entropy_r1_exact": 0.0188, "r1_speedup_vs_uds_gram": 1.877, "daytime_sketch_overhead_ratio": 0.0159, "gate_components": {"bottleneck_exists": true, "gram_equivalence_verified": true, "iso_budget_matched": true, "daytime_overhead_ok": true, "beats_uds_and_random_iso_time": true, "beats_cached_scalar_entropy_iso_time": false}}`

## 2. 一句话死因与避坑教训
- Certified by independent codex-auditor kill_check r1 (AUDIT_PASS, P0=0, P1=0): Passed 5/6 gates (UDS scoring=45.5% of nighttime GPU; daytime overhead=+1.59%; Gram equiv verified 1.28e-4; R1 K=4/16 beat UDS +3.75pp at 1.88x speedup, Random +7.50pp, Entropy +1.88pp; INT4 R2 beat Entropy +1.88pp with sketch_rho=0.877 vs ent_rho=0.566), but missed the sole preregistered BF16 Regime 2 iso-time gate vs Cached Scalar Entropy (tied 76/160 vs 76/160) because naively spending the 1.88x saved time by widening per-minibatch selection from K=4/16 (25%) to K=8/16 (50%) diluted training with redundant glaive logs (dropping P3-07 from 49.38% at K=4 down to 47.50% at K=8). Key pivot lesson: invest saved nighttime budget in depth (2x passes on Top-25%) or energy saving rather than widening into low-utility tail.
