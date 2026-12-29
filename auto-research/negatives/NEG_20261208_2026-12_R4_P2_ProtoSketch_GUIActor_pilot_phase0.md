# 负样本与失败路线沉淀：`NEG_20261208_2026-12_R4_P2_ProtoSketch_GUIActor_pilot_phase0`

- **日期**：`2026-12-08`
- **关联 Idea / 路线**：`2026-12_R4_P2_ProtoSketch_GUIActor` / `pilot/phase0`
- **源头论文与轨道**：`GUI-Actor (NeurIPS 2025, microsoft/GUI-Actor-3B-Qwen2.5-VL)` ｜ `UbiComp`
- **失败阶段**：`Stage 2 Pilot Phase-0`
- **revoked**：`false`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `False`
- `kill_condition_triggered`: `True`
- `latency_source`: `measured_gpu`
- `kv_bytes_read_frac`: `{"baseline": 1.0, "method": 1.0}`
- `delta_summary`: `{"p203_vs_zs_pp": -0.625, "p203_t64_vs_clip_pp": -0.625, "p203_full_vs_clip_pp": -0.625, "p205_vs_zs_pp": -8.125, "p205_vs_nn_pp": -6.875, "combined_vs_zs_pp": -8.125, "control_forgetting_pp": 0.0, "control_p203_max_logit_diff": 0.0, "control_p205_max_logit_diff": 0.0, "control_comb_max_logit_diff": 0.0, "revoked_max_logit_diff": 0.0, "surviving_max_logit_diff": 0.0, "revoked_hit_diff": 0, "revoked_checked_count": 160, "surviving_checked_count": 1120}`

## 2. 一句话死因与避坑教训
- Clean scientific falsification on ScreenSpot-Pro 8 target apps (160 unseen-instruction queries + 20 control, kill_check AUDIT_PASS, 0 P0, route GUARD_PASS, provenance_status=OK): ZeroShot GUI-Actor-3B hit 41.25% (66/160, matching published 42.2%, Top-64 recall 70.6%), and systems plumbing worked (<0.28s/app backbone-free adapt, 23.8 MiB alloc, 7.1 KB capsule, 1.08 us exact O(1) revocation), but P2-03 3-shot pointer prototypes scored 40.62% (-0.625pp vs ZeroShot & CLIP-crop kNN 41.25%) and P2-05 12-screen backbone-free micro-adapter overfit to 33.12% (-8.125pp). ScreenSpot-Pro errors are query-specific visual-lexical disambiguation errors, not app-global static visual biases.
