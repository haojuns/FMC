# 负样本与失败路线沉淀：`NEG_20261208_2026-12_R4_P2_LLMAsleep_ViTCapsule_pilot_phase0`

- **日期**：`2026-12-08`
- **关联 Idea / 路线**：`2026-12_R4_P2_LLMAsleep_ViTCapsule` / `pilot/phase0`
- **源头论文与轨道**：`GUI-Actor (NeurIPS 2025, microsoft/GUI-Actor-3B-Qwen2.5-VL)` ｜ `MobiCom`
- **失败阶段**：`Stage 2 Pilot Phase-0`
- **revoked**：`false`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `False`
- `kill_condition_triggered`: `True`
- `latency_source`: `measured_gpu`
- `kv_bytes_read_frac`: `{"baseline": 0.0, "method": 0.0, "full_vlm_upper_bound": 1.0}`
- `delta_summary`: `{"speedup_vs_full_autoreg_x": 3.366, "speedup_vs_full_prefill_x": 1.352, "vram_reduction_pct": 4.11, "ours_vs_vit_tmpl_pp": 9.73, "ours_vs_coord_macro_pp": 21.24, "ours_vs_full_vlm_pp": -42.48, "guard_within_app_macro_vs_pkg_auroc": 0.3518}`

## 2. 一句话死因与避坑教训
- Clean scientific falsification on 436 real AndroidControl PNGs (kill_check AUDIT_PASS, 0 P0, 0 P1, route GUARD_PASS, provenance_status=OK, standalone_vit_max_abs_diff=0.0): (1) Gate 1: while sp_auto=3.366x passed >=3.0x and allocated VRAM dropped 80.2% (1.43 vs 7.22 GiB), ViT alone consumes 74% of single-pass prefill latency (122.1 vs 165.0 ms -> sp_pref=1.352x < 1.8x); (2) Gate 2: skipping all 36 LLM layers collapses 113 unseen-instruction same-app grounding from 90.27% (Full_GUIActor_3B) to 47.79% (52.94% retention << 85% gate, despite beating ViT_Cosine_Template_Match 38.05% by +9.73pp and Relative_Coord_Macro 26.55% by +21.24pp); (3) Gate 3: within-app modal macro-AUROC passed strongly at 0.8518 vs package-only 0.5000, but unseen-app AUROC 0.7518 and pooled 0.8073 fell below 0.85.
