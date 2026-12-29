# 负样本与失败路线沉淀：`NEG_20261209_2026-12_MemAgent_Unified3Module_Flagship_pilot_phase0`

- **日期**：`2026-12-09`
- **关联 Idea / 路线**：`2026-12_MemAgent_Unified3Module_Flagship` / `pilot/phase0`
- **源头论文与轨道**：`MemAgent (ICLR 2026 Oral, arXiv:2507.02259, RL-MemoryAgent-7B)` ｜ `MobiCom`
- **失败阶段**：`pilot_phase0`
- **revoked**：`false`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `True`
- `kill_condition_triggered`: `True`
- `latency_source`: `measured_gpu`
- `kv_bytes_read_frac`: `{"baseline": 1.0, "method": 0.005016094813425768}`
- `delta_summary`: `{"full_mem_decode_share_of_e2e": 0.9307750367421651, "sp_overall_vs_full": 13.28613696461984, "sp_112k_vs_full": 18.498559081161787, "sp_vs_prompted_none": 5.088386398980307, "sp_vs_m1_only": 1.7346032292185847, "sp_vs_m1_m2": 1.2214176881767294, "sp_vs_m1_m3": 1.3537314804017995, "bf16_em_delta_vs_full_pp": -8.333333333333336, "bf16_f1_delta_vs_full_pp": -11.904761904761891, "bf16_em_delta_vs_minilm_pld_pp": 16.666666666666664, "bf16_f1_delta_vs_minilm_pld_pp": 9.474206349206355, "distinct_kv_footprint_frac": 0.005016094813425768, "distinct_kv_footprint_cut_pct": 99.49839051865742, "unbatched_query_kv_frac": 0.019873356418312435, "unbatched_query_kv_cut_pct": 98.01266435816875, "int4_sp_vs_full_int4": 4.8871337380925635, "int4_sp_vs_m1_int4": 1.0542699074331165, "int4_em_delta_vs_full_int4_pp": -16.66666666666667, "int4_f1_delta_vs_full_int4_pp": -20.456349206349202, "int4_weights_gib": 5.164423942565918, "int4_unified_peak_alloc_gib": 6.321890354156494, "int4_unified_peak_reserved_gib": 6.48046875}`

## 2. 一句话死因与避坑教训
- Gate 1 (5/5 PASS: 13.29x overall BF16 E2E speedup, 18.50x on 112K with 0.00pp EM drop, 5.09x vs Prompted_NONE, monotonic ablations 12.53s<15.30s<16.96s<21.73s) and Gate 3 (4/4 PASS: -99.50% distinct KV footprint / -98.01% unbatched KV, 5.164 GiB packed W4A16-G128 weights, 6.322/6.480 GiB peak alloc/res across all 12/12 Pass-2 INT4 streams, 19.38M Triton GEMV + 386.7K Matmul / 0 eager fallbacks) both PASSED; M2 (+1.42x, -91% extra KV, 0.00pp BF16 EM drop, +1.67pp INT4 F1 gain) and M3 (+1.28x, 0.00pp BF16 EM/F1 loss across 24/24 streams, 0/12 INT4 premature stops, 0.7041->0.7020 INT4-invariant log-odds AUROC) worked cleanly. Gate 2 FAILED (2/5 PASS, 3/5 FAIL: -8.33pp BF16 EM [13/24 vs 15/24], -11.90pp BF16 F1 [61.81% vs 73.71%], -16.67pp INT4 EM [5/12 vs 7/12]) strictly because M1's aggressive max(feasible) scalar threshold tau_m1=0.3666 (tier=1, 1/23 cal miss, 31/142=21.8% cal active) collapsed eval active rate to 17.7% (62/350, 84.8% gold recall) in BF16 and 9.0% (19/210, 56.5% gold recall) under W4A16 INT4 downward score shift despite 99.4% INT4-immune ranking (m1_auroc_bf16=0.9389 vs m1_auroc_int4=0.9330). Separately, gpu_excl flagged 1 single 1073.10ms NVML RM-lock poll gap (>1000ms cap) across 554,515 samples (p50=10.11ms, p99=148.61ms, 0 foreign PIDs/mem/util/errors). Observed chunks: 142 cal / 350 eval (vs 141 / 351 planned; P1-01).
