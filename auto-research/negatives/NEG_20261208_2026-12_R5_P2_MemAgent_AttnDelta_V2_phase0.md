# 负样本与失败路线沉淀：`NEG_20261208_2026-12_R5_P2_MemAgent_AttnDelta_V2_phase0`

- **日期**：`2026-12-08`
- **关联 Idea / 路线**：`2026-12_R5_P2_MemAgent_AttnDelta_V2` / `phase0`
- **源头论文与轨道**：`MemAgent (ICLR 2026 Oral, arXiv:2507.02259)` ｜ `Unknown`
- **失败阶段**：`Stage 2 Pilot Phase-0`
- **revoked**：`false`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `None`
- `kill_condition_triggered`: `None`
- `latency_source`: `None`
- `kv_bytes_read_frac`: `null`
- `delta_summary`: `{}`

## 2. 一句话死因与避坑教训
- Certified kill_check r1 (AUDIT_PASS, p0=0, p1=0, provenance_status=OK, route=GUARD_PASS) on 28 fresh zero-leakage eval_400 examples (331 chunks): Clean 2x2 disentanglement proved Module 1 (Pure-Attn zero-decode prefill gate) STRONGLY WORKS (FullPureAttn AUROC=0.9671, DeltaPureAttn=0.9648, Recall@3=96.43% crushing MiniLM 0.9097 & BM25 0.8844; closed-loop M1_Only achieved 5.09x E2E speedup 106.6s->20.9s with exact 0.00pp EM drop 57.14%==57.14%, beating Prompted_NONE 2.40x/+3.57pp, StateBM25 1.28x/+3.57pp EM/+7.14pp SubEM, StateMiniLM +14.29pp EM/+25.0pp SubEM), WHEREAS Module 2 (CONCISE_DELTA_INSTR prompt tweak) FAILED with negative 2x2 interaction (-3.57pp EM, -2.14pp F1, only 1.13x over M1_Only). Also revealed post-M1 Amdahl bottleneck: full 28-layer prefill of all 331 chunks is now 43.5% (9.1s/20.9s) of M1_Only E2E latency, motivating an architectural M2 (early-layer prefill exit + conformal safe-reject cascade) instead of prompt editing.
