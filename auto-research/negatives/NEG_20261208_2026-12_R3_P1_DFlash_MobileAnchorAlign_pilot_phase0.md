# 负样本与失败路线沉淀：`NEG_20261208_2026-12_R3_P1_DFlash_MobileAnchorAlign_pilot_phase0`

- **日期**：`2026-12-08`
- **关联 Idea / 路线**：`2026-12_R3_P1_DFlash_MobileAnchorAlign` / `pilot/phase0`
- **源头论文与轨道**：`DFlash (ICML 2026, z-lab/dflash, z-lab/Qwen3-4B-DFlash-b16)` ｜ `MobiCom`
- **失败阶段**：`Stage 2 Pilot Phase-0`
- **revoked**：`false`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `False`
- `kill_condition_triggered`: `True`
- `latency_source`: `measured_gpu`
- `kv_bytes_read_frac`: `{"baseline": 1.0, "method": 1.0}`
- `delta_summary`: `{"int4_drift_drop": 0.05970214910873844, "int4_lora_drift_drop": 0.009718074553617999, "downstream_match_share_max": 0.27340823970037453, "combined_anchorable_first_rej_share": 0.5008156606851549, "anchor_vs_vanilla_tau_ratio": 0.967966573816156, "anchor_vs_pld_tau_ratio": 3.5331198714087546, "int4_dflash_speedup_vs_greedy": 3.0488857316135607, "int4_anchor_speedup_vs_greedy": 2.8910254080813074}`

## 2. 一句话死因与避坑教训
- kill_both certified via Claude Opus 5.5 High tiebreak (DISCARD, high confidence, provenance_status=OK): Probe A (P1-08/P1-03) failed with int4_drift_drop=0.0597 (<0.15), int4_lora_drift_drop=0.0097 (<0.15), dm_max=0.273 (0.266 INT4 / 0.273 LoRA, <0.35); Probe B (P1-05/P1-01) failed with anchor_vs_vanilla=0.968 (<1.05), non_anchor_lift=-0.266, anchor_vs_tree2=0.962. Clean-59 exact-match subset confirms identical kill: int4_drift_drop=0.0582, int4_lora_drift_drop=0.0153, anchor_vs_vanilla=0.9663. lossless_exact_match_rate=0.953-0.984 attributed to <=1-ULP BF16 near-tie M=1 vs M=16 rounding (crop_diff=0.0, 0.000pp task-score delta on all arms). Future spec-decode pilots should define lossless gate as token-exact OR <=1-ULP near-tie / FP32 verify.
