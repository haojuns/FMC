# 负样本与失败路线沉淀：`NEG_20261207_2026-12_P3_DayNightDepthAdapt_pilot_phase0`

- **日期**：`2026-12-07`
- **关联 Idea / 路线**：`2026-12_P3_DayNightDepthAdapt` / `pilot/phase0`
- **源头论文与轨道**：`P3_UDS (ICLR 2026)` ｜ `MobiCom`
- **失败阶段**：`pilot_phase0`
- **revoked**：`false`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `False`
- `kill_condition_triggered`: `True`
- `latency_source`: `measured_gpu`
- `kv_bytes_read_frac`: `{"baseline": 1.0, "method": 1.0}`
- `delta_summary`: `{"paired_median_uds_extra_mib": 155.25, "paired_median_uds_latency_overhead_pct": 4.01, "strongest_trivial_2x_minus_uds_1ep": 0.0249, "entropy_depth_minus_uds_1ep": 0.0124, "random_width_minus_uds_1ep": 0.0249, "random_depth_minus_uds_1ep": 0.0062, "headroom_below_perfect": 0.3313}`

## 2. 一句话死因与避坑教训
- Certified Phase-0 kill_check r1 (AUDIT_PASS, P0=0, code_provenance_checked=true): On 100% disjoint seed=209 N=160 split with full 512-token decoding (cap_hit=0, trunc=0), paired daytime UDS extra VRAM=+155.25MiB passed, but under 2x train_sec iso-time target (124.74s) trivial random_width_k8 (40 steps, 120.31s) achieved 66.87% (107/160), beating uds_official_1ep (64.38%, 103/160, 62.37s train + 33.33s score = 95.70s) by +2.50pp (> +2.00pp ceiling), while random_depth (65.00%) and cached_entropy_depth (65.62%) gained +0.62pp/+1.24pp; bottleneck_exists=false blocks Stage 2B method dispatch.
