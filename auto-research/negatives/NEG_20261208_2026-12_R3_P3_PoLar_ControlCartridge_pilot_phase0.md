# 负样本与失败路线沉淀：`NEG_20261208_2026-12_R3_P3_PoLar_ControlCartridge_pilot_phase0`

- **日期**：`2026-12-08`
- **关联 Idea / 路线**：`2026-12_R3_P3_PoLar_ControlCartridge` / `pilot/phase0`
- **源头论文与轨道**：`PoLar (ICML 2026 Oral, tianyi-lab/PoLar)` ｜ `UbiComp`
- **失败阶段**：`Stage 2 Pilot Phase-0`
- **revoked**：`false`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `False`
- `kill_condition_triggered`: `True`
- `latency_source`: `measured_gpu`
- `kv_bytes_read_frac`: `{"baseline": 1.0, "method": 1.0}`
- `delta_summary`: `{"acc_vs_full_pp": -40.0, "acc_vs_static_bi_pp": 0.0, "acc_vs_random_pp": 0.0, "acc_vs_polar_global_pp": 0.0, "acc_vs_bon_transfer_pp": -43.333, "supported_repair_vs_global_pp": 0.0, "supported_repair_vs_bon_pp": 0.0, "routed_e2e_speedup_x": 1.4532}`

## 2. 一句话死因与避坑教训
- Clean scientific falsification on Qwen2.5-3B-Instruct (kill_check AUDIT_PASS, 0 P0, route GUARD_PASS, provenance_status=OK, fixed upstream looped-layer KV collision bug): while executing <=75% depth yields real 1.30x-1.45x batch=1 GPU speedup, zero-backprop layer skipping/looping (<=27/36L) catastrophically collapses strict structured mobile tool-calling adherence to 0/44 across all 352 dev_search trials and 0/60 (0.00%) on dev_eval (vs 40.00% Full_Depth_36L and 43.33% BestOfN_TempTransfer_36L), degrading into fluent conversational chatter/malformed pseudo-JSON.
