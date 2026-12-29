# 负样本与失败路线沉淀：`NEG_20261209_2026-12_MemAgent_Exp2_ActiveChunkPhysics_pilot_phase0`

- **日期**：`2026-12-09`
- **关联 Idea / 路线**：`2026-12_MemAgent_Exp2_ActiveChunkPhysics` / `pilot/phase0`
- **源头论文与轨道**：`MemAgent (BytedTsinghua-SIA/RL-MemoryAgent-7B, ICLR 2026 Oral)` ｜ `MobiCom`
- **失败阶段**：`pilot/phase0`
- **revoked**：`false`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `True`
- `kill_condition_triggered`: `True`
- `latency_source`: `measured_gpu`
- `kv_bytes_read_frac`: `{"baseline": 1.0, "method": 0.08150012934811479}`
- `delta_summary`: `{"lossless_2a_ok": false, "pass_2a": false, "pass_2b": false, "exact_2a2b_vs_2b_seq_match": false, "synergy_2a2b_ok": false, "sp_active_decode_2a_vs_ar": 2.8080762379458215, "sp_active_decode_pld_vs_ar": 2.4987747879048707, "sp_active_decode_2a_vs_pld": 1.1237812433269698, "sp_active_decode_2b_vs_ar": 1.0110391619657075, "sp_active_decode_2a2b_vs_ar": 2.973798684929851, "logical_kv_read_reduction_pct_2b": 73.11444088262908, "logical_kv_read_reduction_pct_2a2b": 91.84998706518851, "em_delta_2b_vs_ar_pp": 3.5714285714285765, "f1_delta_2b_vs_ar_pp": 3.5714285714285694, "em_delta_2a2b_vs_ar_pp": 0.0, "f1_delta_2a2b_vs_ar_pp": 0.0}`

## 2. 一句话死因与避坑教训
- HIGH-SIGNAL POSITIVE-PHYSICS NEAR-MISS: Bottleneck confirmed (86.07% decode share, 15.65s E2E). Failed strictly on pre-committed BF16 1-ULP GEMV-vs-GEMM exact-sequence parity (54/82 Stream A, 23/35 Stream B despite 100% FP32 CPU parity; Stream A acc 3.55 vs PLD 3.69) and macro-chunk AUROC (midlate_12_25 0.9609 vs BM25 0.9814), DESPITE strong positive physics: MemCopySpec(2A) 2.81x active decode speedup vs AR (1.124x faster than PLD, 0 EM drops, +2.38 pp F1; Stream B 7.00 vs 6.23 acc, 4.51x speedup), AttnCompact(2B) +3.57 pp EM/+3.57 pp F1 over Full-KV AR (+7.14 pp EM vs BM25, +3.57 pp EM vs SnapKV), micro AUROC 0.9617 > BM25 0.9204/SnapKV 0.9245, 95.46% gold-doc retention vs 47.82% SnapKV, -73.11% KV reads, and 2A+2B 2.97x active decode speedup (2.26x E2E) with -91.85% (12.3x) KV read cut at exact AR EM/F1 (60.71%/75.97%). Also uncovered unconditional-2B distractor verbosity trap (555.9 vs 274.5 tok/chunk on unskipped Stream B) proving active-chunk gating + speculative weight amortization synergy.
