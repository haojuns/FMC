# 负样本与失败路线沉淀：`NEG_20261224_2026-12_FluxMem_ReversibleROI_pilot_phase0`

- **日期**：`2026-12-24`
- **关联 Idea / 路线**：`2026-12_FluxMem_ReversibleROI` / `pilot/phase0`
- **源头论文与轨道**：`FluxMem: Adaptive Hierarchical Memory for Streaming Video Understanding (CVPR 2026, arXiv:2603.02096, ShareLab-SII/FluxMem)` ｜ `MobiCom`
- **失败阶段**：`pilot`
- **revoked**：`false`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `False`
- `kill_condition_triggered`: `True`
- `latency_source`: `measured_gpu`
- `kv_bytes_read_frac`: `{"baseline": null, "method": null}`
- `delta_summary`: `{"S_8s": {"A1": 4, "A2": -4, "A2c": -2, "A3": -2, "A4": -1, "A4b": -1}, "S_45s": {"A1": 0, "A2": -3, "A2c": -4, "A3": -2, "A4": -1, "A4b": -1}}`

## 2. 一句话死因与避坑教训
- Certified kill_check AUDIT_PASS (0 P0, run on exclusive cityu A800 GPU 6; status=INCOMPLETE_NO_ADVANCE, decision_valid=false due to real 36.62 MB > 32 MiB H.264 CRF-23 ring overflow on S_45s item #58). Scientifically: (1) S_8s (40/40 complete) failed Gate 1 & Gate 2 — trivial A2_LatestPeriodic (0 B index) hit 36/40 (90.0%), beating A0_FullRes (34/40), A2c (34/40), A3_CLIP (34/40), and A5_ReversibleROI (32/40, 80.0%); (2) A5 lost to BOTH matched-trigger spatial controls A4_SameTimeWholeFrame (33/40; 10/17) and A4b_RandomROI (33/40; 10/17) because 10% TAS/SDC survivors are motion outliers whose 25%-area crops clip out text already legible in 448x448 whole frames; (3) S_45s (17/20 completed) had A5=9/17 vs A2c=13/17 (mathematically impossible to pass even with 3/3 remaining wins: max 12-13).
