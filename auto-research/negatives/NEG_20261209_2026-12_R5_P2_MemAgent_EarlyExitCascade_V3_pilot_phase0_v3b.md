# 负样本与失败路线沉淀：`NEG_20261209_2026-12_R5_P2_MemAgent_EarlyExitCascade_V3_pilot_phase0_v3b`

- **日期**：`2026-12-09`
- **关联 Idea / 路线**：`2026-12_R5_P2_MemAgent_EarlyExitCascade_V3` / `pilot/phase0_v3b`
- **源头论文与轨道**：`MemAgent (ICLR 2026 Oral, arXiv:2507.02259)` ｜ `MobiCom`
- **失败阶段**：`pilot/phase0_v3b`
- **revoked**：`false`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `False`
- `kill_condition_triggered`: `True`
- `latency_source`: `measured_gpu`
- `kv_bytes_read_frac`: `{"baseline": 1.0, "method": 0.16263494532736233}`
- `delta_summary`: `{"m1m2_sp_vs_full": 5.542956286733096, "m1m2_sp_vs_none": 3.7201680193155005, "m1m2_sp_vs_m1_28l": 1.1999955081330784, "m1m2_sp_vs_m1_early": 3.4091746693106932, "m1m2_sp_vs_m2_28l": 0.8967685040800446, "m1m2_sp_vs_fused": 1.1682220542489323, "m1m2_lat_ratio_vs_minilm": 1.2571964833320464, "m1m2_sp_vs_bm25": 0.2324353730763485, "m1m2_em_delta_vs_full_pp": -14.285714285714292, "m1m2_f1_delta_vs_full_pp": -11.252834467120174, "m1m2_em_delta_vs_m1_28l_pp": -10.714285714285715, "m1m2_f1_delta_vs_m1_28l_pp": -8.248299319727884, "m1m2_em_delta_vs_fused_pp": -3.5714285714285765, "m1m2_f1_delta_vs_fused_pp": -0.5102040816326507, "interaction_2x2_e2e_ms": -36110.867640103344, "interaction_2x2_active_chunks_per_ex": -4.607142857142857, "interaction_2x2_active_chunks_total": -129, "prefill_layer_reduction_pct": 73.64982578397212, "decode_kv_bytes_reduction_pct": 83.73650546726377, "paired_bootstrap_ci95": {"m1m2_vs_full_em_ci95_pp": [-32.142857142857146, 0.0], "m1m2_vs_full_f1_ci95_pp": [-26.53061224489796, 2.8344671201814062], "m1m2_vs_m1_28l_f1_ci95_pp": [-21.258503401360546, 3.231292517006802], "m1m2_vs_fused_f1_ci95_pp": [-10.714285714285714, 8.16326530612245], "m1m2_vs_minilm_f1_ci95_pp": [-14.285714285714285, 7.142857142857142], "interaction_2x2_sign_convention": "Method - M1_Early - M2_28L + M1_28L (negative = super-additive reduction)", "interaction_2x2_e2e_ms_ci95": [-52272.14404255418, -23216.268901546886], "interaction_2x2_active_chunks_per_ex_ci95": [-5.428571428571429, -3.857142857142857], "interaction_2x2_active_chunks_total_ci95": [-152.0, -108.0]}}`

## 2. 一句话死因与避坑教训
- Clean zero-leakage falsification on sealed V3b (28 ex, 328 chunks, 51 gold): all sanity/parity/replay checks passed (18/18), but Method_M1M2_EarlyExit_SafeCascade failed all four preregistered gates (5.54x vs 6.0x Full, 1.26x MiniLM lat, EM 42.86% / F1 59.21% vs Full 57.14% / 70.46%, EarlyL16 AUROC 0.8139 vs 0.92 floor and 86.81% vs 95% of Full28L 0.9376, 1.20x vs 1.30x M1_Full28L). Root causes: (1) cross-attention evidence routing in RL-MemoryAgent-7B emerges predominantly in deep layers 16..27 (+0.1237 AUROC: L16=0.8139 -> Full28L=0.9376), breaking early prefill exit; (2) static-threshold BM25+MiniLM safe-reject suffered cross-split calibration shift (236/328 rejected, 15/51=29.4% gold misses). Conversely, frozen Ablation_M1_Full28L_PureAttn held up cross-split (0.9376 AUROC, 4.62x speedup, 71.43%==71.43% SubEM parity, 53.57% EM / 67.46% F1).
