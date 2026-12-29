# 负样本与失败路线沉淀：`NEG_20261209_2026-12_MemAgent_Exp3_EarlyStopAndScale_pilot_phase0`

- **日期**：`2026-12-09`
- **关联 Idea / 路线**：`2026-12_MemAgent_Exp3_EarlyStopAndScale` / `pilot_phase0`
- **源头论文与轨道**：`MemAgent (ICLR 2026 Oral, RL-MemoryAgent-7B)` ｜ `MobiCom`
- **失败阶段**：`pilot_phase0`
- **revoked**：`false`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `True`
- `kill_condition_triggered`: `True`
- `latency_source`: `measured_gpu`
- `kv_bytes_read_frac`: `{"baseline": 0.8026316384747915, "method": 0.8048881595885042, "origin_full_stream": 1.0}`
- `delta_summary`: `{"em_vs_fixed_prefix_pp": 0.0, "paired_all_ss_vs_fixed": {"wins": 1, "losses": 1, "ties": 18, "n": 20}, "em_vs_origin_pp": -4.999999999999993, "speedup_vs_origin_x": 1.2157036707897535, "speedup_vs_origin_invalid_reason": null, "hp112k_speedup_x": 1.2659244350115852, "hp112k_speedup_invalid_reason": null, "replay_diag_all_origin_ms": 171445.97709430382, "replay_diag_all_ss_ms": 141026.12438681535, "replay_diag_hp112k_origin_ms": 265910.3764810134, "replay_diag_hp112k_ss_ms": 210052.32944933232}`

## 2. 一句话死因与避坑教训
- S_suff (boxed-answer log-prob) fails 3A & 3B due to GRPO overconfidence saturation (tau=0.9999995, AUROC 0.684 on 112K / 0.679 on 2Wiki / collapses -0.250 under W4A16-G128 INT4); however, 1-token Verbalized YES/NO prefill (AUROC 0.921 on 112K, 0.888 on 2Wiki, 0.976 under INT4; 0pp EM drop, 1.39x speedup on 112K) and zero-decode PrefillAttn(layers 14/18/22) (AUROC 0.927 on 112K, 0.883 on 2Wiki, 0.914 under INT4; 0.0 MB VRAM delta) are INT4-immune and zero-shot transferable.
