# 负样本与失败路线沉淀：`NEG_20261208_2026-12_R4_P3_UISkillTransducer_pilot_phase0`

- **日期**：`2026-12-08`
- **关联 Idea / 路线**：`2026-12_R4_P3_UISkillTransducer` / `pilot/phase0`
- **源头论文与轨道**：`AWM (ICML 2025, zorazrw/agent-workflow-memory) + Skill-Pro (ICML 2026 Spotlight)` ｜ `MobiCom`
- **失败阶段**：`Stage 2 Pilot Phase-0`
- **revoked**：`false`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `False`
- `kill_condition_triggered`: `True`
- `latency_source`: `measured_gpu`
- `kv_bytes_read_frac`: `{"baseline": 1.0, "method": 1.0}`
- `delta_summary`: `{"ours_vs_exact_coverage_pp": -10.0, "ours_vs_exact_precision_pp": 42.61, "e2e_speedup_vs_baseline": 1.097, "e2e_speedup_vs_awm": 1.085, "e2e_speedup_vs_exact_hybrid": 0.856, "step_acc_delta_vs_baseline_pp": 3.07, "step_acc_delta_vs_awm_pp": -0.77, "step_acc_delta_vs_exact_hybrid_pp": 2.3}`

## 2. 一句话死因与避坑教训
- Clean scientific falsification on Mind2Web 10-website 3-train->2-eval cross-task split (130 eval steps, kill_check AUDIT_PASS, 0 P0, 0 P1, route GUARD_PASS, provenance_status=OK): while anti-unified contrastive guards lifted bypass precision +42.61pp over ExactSelector_Replay (60.00% vs 17.39%) and lifted Qwen2.5-3B step_acc +3.07pp (15.38% vs 12.31%) at 0.12ms bypass and 3.52 KB/app, cross-task workflow overlap across 3 diverse Mind2Web tasks/website is too sparse (coverage 7.69% << 35% gate, E2E speedup 1.097x << 1.50x gate; rules matched a candidate on only 11/130 steps even pre-filtering).
