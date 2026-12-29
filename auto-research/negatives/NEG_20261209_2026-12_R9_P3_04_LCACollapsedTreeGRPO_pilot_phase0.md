# 负样本与失败路线沉淀：`NEG_20261209_2026-12_R9_P3_04_LCACollapsedTreeGRPO_pilot_phase0`

- **日期**：`2026-12-09`
- **关联 Idea / 路线**：`2026-12_R9_P3_04_LCACollapsedTreeGRPO` / `pilot/phase0`
- **源头论文与轨道**：`TTRL: Test-Time Reinforcement Learning (NeurIPS 2025, arXiv:2504.16084v3)` ｜ `MobiCom`
- **失败阶段**：`pilot/phase0`
- **revoked**：`false`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `False`
- `kill_condition_triggered`: `True`
- `latency_source`: `measured_gpu`
- `kv_bytes_read_frac`: `{"baseline": 0.401705, "method": 0.630936, "flattened_treepo": 1.0, "logical_attn_read_only_baseline": 0.40692, "logical_attn_read_only_method": 0.640232, "kv_accounting_source": "analytical_from_executed_tensor_shapes_incl_cache_maint"}`
- `delta_summary`: `{"diag_maj_vs_fixed40_pp": 0.0833, "diag_dev_eval_vs_flat6_pp": 2.0, "diag_dev_eval_vs_fixed40_pp": 1.0, "stress_tok_cut_vs_flat_pct": 70.312, "stress_tok_cut_vs_pg_pct": 61.224, "stress_head_cut_vs_sametree_pct": 43.818, "stress_dyn_vram_cut_vs_flat_pct": 70.796, "stress_dyn_vram_cut_vs_pg_pct": 59.933, "stress_speedup_vs_flat": 0.7325, "stress_speedup_vs_pg": 1.2173, "stress_speedup_vs_sametree": 0.9556, "real_exec_tok_cut_vs_flat_pct": 69.031, "real_exec_tok_cut_vs_pg_pct": 63.875, "real10_gradckpt_speedup_vs_flat": 1.4498, "real10_faster_valid_flat_engine": "Flattened_TreePO", "maj_flat16_minus_method_pp": 6.6667, "maj_method_minus_flat6_pp": -2.5833, "kv_read_frac_method_minus_flat6": 0.229232}`

## 2. 一句话死因与避坑教训
- Phase-0 pilot decisively falsified on NVIDIA L40 (kill_check=AUDIT_PASS r1, 0 P0/0 P1, route=GUARD_PASS, provenance=OK): (1) Gate 3 unlabeled TTRL majority-vote poisoned by correlated tree leaves — Method maj@16=73.33% vs Flat_N16 80.00% (-6.67pp, FAIL <=1.0pp) and IsoToken_Flat_N6 75.92% (-2.58pp, FAIL >=+4.0pp), virtually tied with blind FixedDepth40 (73.25%, +0.08pp); informative pseudo-label accuracy collapsed from 75.00%/75.68% (flat) to 54.05% (tree, fork flip rate 24.43%); unseen dev_eval pass@1 dropped to 64.0% vs Base_ZeroShot 67.0% (-3.0pp) and Flat_N16 67.0% (-3.0pp). (2) Gate 2 core m2 novelty (zero-sum balanced-edge skip) rarely fired on real TTRL trees — only 63/548 (11.5%) internal edges balanced, skipping 6,650/148,643 (4.47%) LM-head tokens (and only 1,025/148,586 = 0.69% during live TTRL training), yielding 0.0009 GiB VRAM delta and 1.048x step time over deduplicated SameTree_PerLeaf_Uncollapsed on real-10 paired gradckpt; on the controlled K=16 L=512 stress tree it achieved 43.82% head cut (<50% registered endpoint, 0.008 GiB VRAM delta, 0.956x slower than SameTree), while tiled tree SDPA was slower than native batched FlashAttention (0.733x stress) and missed 1.50x on real-10 cu_seqlens FlashAttention (1.450x; SameTree alone already achieves 1.383x). (3) Gate 0 KV-sliced tree rollout read 19.41 TB (63.09% of Flat_N16) vs 12.36 TB (40.17%) for IsoToken_Flat_N6 (+22.92pp, FAIL <=10pp) at 7.1x slower rollout wall-clock (2106.7s vs 296.0s). (4) Gate 1 FP32 36L rel_l2=2.86e-5 (>1e-5, grad_cos=0.99999999964, same ~2.9e-5 CUDA matmul floor as PrefixGrouper/SameTree) and BF16 cross-kernel drift reduced grad_cos to 0.977 (real captured tree) / 0.740 (synthetic balanced tree).
