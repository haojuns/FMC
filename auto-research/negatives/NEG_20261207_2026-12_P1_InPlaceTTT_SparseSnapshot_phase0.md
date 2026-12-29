# 负样本与失败路线沉淀：`NEG_20261207_2026-12_P1_InPlaceTTT_SparseSnapshot_phase0`

- **日期**：`2026-12-07`
- **关联 Idea / 路线**：`2026-12_P1_InPlaceTTT_SparseSnapshot` / `phase0`
- **源头论文与轨道**：`In-Place-TTT (ICLR 2026 Oral, ByteDance-Seed/In-Place-TTT)` ｜ `MobiCom`
- **失败阶段**：`Stage 2 Pilot Phase-0`
- **revoked**：`false`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `False`
- `kill_condition_triggered`: `True`
- `latency_source`: `measured_gpu`
- `kv_bytes_read_frac`: `{"scope": "prefix_kv_cache_bytes_only_over_full_bf16_kv", "no_context": 0.0, "full_kv_no_ttt": 1.0, "full_kv_ttt_official": 1.0, "pure_fast_weight_snapshot": 0.0, "mismatched_fast_weight_snapshot": 0.0, "snapkv_kv_bf16_isobyte": 0.1746, "snapkv_kv_int8_isobyte": 0.1746}`
- `delta_summary`: `{"p106_nll_gain_all6": -0.0003, "p106_top_k3_vs_last_k3_nll": 8e-05, "p106_top_k2_vs_last_k2_nll": 0.00013, "p106_post_vs_pre_cnll_auroc": 0.0194, "p106_ttt_vs_best_trivial_auroc": -0.0018, "p107_snap_vs_nocontext_em": -0.125, "p107_snap_vs_nocontext_f1": -0.0739, "p107_snap_vs_mismatch_em": 0.0, "p107_snap_vs_mismatch_f1": 0.0068, "p107_snap_vs_snapkv_bf16_em": 0.0417, "p107_snap_vs_snapkv_int8_em": -0.0417}`

## 2. 一句话死因与避坑教训
- All 3 mechanism premises falsified on real 4B TTT ckpt + LongMemEval 8k-16k (upper-bound QA 91.67% EM verified): (1) TTT prefill overhead only +1.09% (+18.25ms, already 6/36 layers) with NLL gain -0.00030 nats; (2) fast weights do not absorb chunks standalone (post-TTT NLL worsens -0.1557 nats, AUROC 0.6626 < zero-overhead pre_entropy 0.6644); (3) pure_fast_weight_snapshot (285 MiB) gets 8.33% EM = exact tie with mismatched user snapshot (8.33%) and -12.5pp below no_context (20.83%). Audited kill_check=AUDIT_PASS (0 P0, 0 P1), provenance_status=OK.
